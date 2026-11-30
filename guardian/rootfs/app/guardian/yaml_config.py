"""Leitura e documentação dos arquivos YAML de configuração do Home Assistant.

Entende as tags específicas do HA (!include, !include_dir_*, !secret, !env_var, !input)
e segue os includes a partir do configuration.yaml. Valores de segredos NUNCA são lidos:
de secrets.yaml só coletamos os nomes das chaves, e valores sensíveis escritos em texto
puro são mascarados antes de entrarem no relatório.
"""
from __future__ import annotations

import fnmatch
import os
import re
from typing import Any

import yaml

SENSITIVE_KEYS = re.compile(
    r"(pass(word|wd)?|secret|token|api[_-]?key|client[_-]?secret|auth|credential|private[_-]?key|"
    r"webhook[_-]?id|latitude|longitude|elevation)$", re.IGNORECASE)
# Linhas "chave: valor" com valor literal em chave sensível (não !secret)
_SENSITIVE_LINE = re.compile(
    r"^(?P<prefix>\s*-?\s*(?P<key>[\w-]+)\s*:\s*)(?P<value>(?!!secret)(?!!env_var)[^\s#].*?)\s*(?P<comment>#.*)?$")
MAX_FILE_BYTES = 512 * 1024
MAX_FILES = 300
REDACTED = "«oculto pelo Guardian»"


class Tagged:
    """Valor com tag do HA, preservado para documentação."""

    def __init__(self, tag: str, value: str) -> None:
        self.tag = tag
        self.value = value

    def __repr__(self) -> str:
        return f"{self.tag} {self.value}"


class _Loader(yaml.SafeLoader):
    pass


def _tag_constructor(loader: yaml.Loader, node: yaml.Node) -> Tagged:
    value = loader.construct_scalar(node) if isinstance(node, yaml.ScalarNode) else str(loader.construct_object(node))
    return Tagged(node.tag, str(value))


for _tag in ("!include", "!include_dir_list", "!include_dir_named", "!include_dir_merge_list",
             "!include_dir_merge_named", "!secret", "!env_var", "!input"):
    _Loader.add_constructor(_tag, _tag_constructor)
# Qualquer outra tag desconhecida
_Loader.add_multi_constructor("!", lambda loader, suffix, node: _tag_constructor(loader, node))


def redact_text(text: str) -> str:
    """Mascara valores literais de chaves sensíveis em um texto YAML."""
    out = []
    for line in text.splitlines():
        m = _SENSITIVE_LINE.match(line)
        if m and SENSITIVE_KEYS.search(m.group("key")) and m.group("value") not in ("|", ">", "''", '""'):
            line = f"{m.group('prefix')}{REDACTED}" + (f"  {m.group('comment')}" if m.group("comment") else "")
        out.append(line)
    return "\n".join(out)


def to_plain(obj: Any) -> Any:
    """Converte para estruturas serializáveis em JSON (Tagged -> string '!tag valor')."""
    if isinstance(obj, Tagged):
        return repr(obj)
    if isinstance(obj, dict):
        return {str(k): REDACTED if (SENSITIVE_KEYS.search(str(k)) and not isinstance(v, (Tagged, dict, list))
                                     and v not in (None, ""))
                else to_plain(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [to_plain(v) for v in obj]
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    return str(obj)


class ConfigReader:
    def __init__(self, config_dir: str) -> None:
        self.root = os.path.realpath(config_dir)
        self.files: dict[str, dict[str, Any]] = {}
        self.plaintext_secrets: list[str] = []
        self.errors: list[str] = []
        self._secrets_used: set[str] = set()

    def _rel(self, path: str) -> str:
        return os.path.relpath(path, self.root)

    def _inside(self, path: str) -> bool:
        real = os.path.realpath(path)
        return real == self.root or real.startswith(self.root + os.sep)

    def read(self) -> dict[str, Any]:
        main = os.path.join(self.root, "configuration.yaml")
        if not os.path.isfile(main):
            return {"available": False}
        parsed = self._load_file(main, included_by=None)
        top = parsed if isinstance(parsed, dict) else {}
        raw_top = self.files.get("configuration.yaml", {}).get("_raw")
        raw_top = raw_top if isinstance(raw_top, dict) else top

        domains = []
        for key, val in raw_top.items():
            domains.append({"domain": str(key), "source": describe_source(val)})

        packages = {}
        ha = top.get("homeassistant") if isinstance(top.get("homeassistant"), dict) else {}
        pk = ha.get("packages")
        if isinstance(pk, dict):
            packages = {name: sorted(map(str, v.keys())) if isinstance(v, dict) else describe_source(v)
                        for name, v in pk.items()}
        elif isinstance(pk, Tagged):
            packages = {"(diretório)": repr(pk)}

        return {
            "available": True,
            "domains": domains,
            "homeassistant": to_plain({k: v for k, v in ha.items() if k != "packages"}),
            "packages": packages,
            "default_config": "default_config" in top,
            "recorder": to_plain(top.get("recorder")) if "recorder" in top else None,
            "logger": to_plain(top.get("logger")) if "logger" in top else None,
            "http": to_plain(top.get("http")) if "http" in top else None,
            "secret_names": self._secret_names(),
            "secrets_used": sorted(self._secrets_used),
            "plaintext_secrets": self.plaintext_secrets,
            "files": [self.files[k] for k in sorted(self.files, key=lambda p: (p != "configuration.yaml", p))],
            "errors": self.errors,
        }

    def _load_file(self, path: str, included_by: str | None) -> Any:
        rel = self._rel(path)
        if rel in self.files:
            return self.files[rel].get("_parsed")
        if len(self.files) >= MAX_FILES or not self._inside(path):
            return None
        try:
            size = os.path.getsize(path)
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read(MAX_FILE_BYTES)
        except OSError as err:
            self.errors.append(f"{rel}: {err}")
            return None
        entry: dict[str, Any] = {"path": rel, "size": size, "included_by": included_by,
                                 "lines": text.count("\n") + 1, "truncated": size > MAX_FILE_BYTES,
                                 "content": redact_text(text)}
        self.files[rel] = entry
        try:
            data = yaml.load(text, Loader=_Loader)  # noqa: S506 - loader seguro com tags do HA
        except yaml.YAMLError as err:
            self.errors.append(f"{rel}: YAML inválido — {err}")
            entry["error"] = str(err)
            return None
        self._scan_values(data, rel, [])
        entry["_raw"] = data
        data = self._resolve(data, os.path.dirname(path), rel)
        entry["_parsed"] = data
        entry["top_keys"] = sorted(map(str, data.keys())) if isinstance(data, dict) else []
        return data

    def _scan_values(self, obj: Any, rel: str, path: list[str]) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                key = str(k)
                if isinstance(v, Tagged) and v.tag == "!secret":
                    self._secrets_used.add(v.value)
                elif isinstance(v, (str, int, float)) and SENSITIVE_KEYS.search(key) and str(v).strip() \
                        and key.lower() not in ("latitude", "longitude", "elevation") and not str(v).startswith("{{"):
                    self.plaintext_secrets.append(f"{rel}: {'.'.join(path + [key])}")
                self._scan_values(v, rel, path + [key])
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                self._scan_values(v, rel, path + [str(i)])

    def _resolve(self, obj: Any, base: str, rel: str) -> Any:
        """Substitui !include* pelo conteúdo, registrando os arquivos visitados."""
        if isinstance(obj, Tagged):
            target = os.path.join(base, obj.value)
            if obj.tag == "!include":
                return self._load_file(target, rel) if os.path.isfile(target) else obj
            if obj.tag.startswith("!include_dir") and os.path.isdir(target):
                loaded: dict[str, Any] = {}
                for dirpath, dirnames, filenames in os.walk(target):
                    dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
                    for fn in sorted(fnmatch.filter(filenames, "*.yaml")):
                        if fn == "secrets.yaml":
                            continue
                        full = os.path.join(dirpath, fn)
                        loaded[os.path.splitext(fn)[0]] = self._load_file(full, rel)
                if obj.tag in ("!include_dir_named", "!include_dir_merge_named"):
                    merged: dict[str, Any] = {}
                    for name, val in loaded.items():
                        if obj.tag == "!include_dir_named":
                            merged[name] = val
                        elif isinstance(val, dict):
                            merged.update(val)
                    return merged
                items: list[Any] = []
                for val in loaded.values():
                    if obj.tag == "!include_dir_merge_list" and isinstance(val, list):
                        items.extend(val)
                    elif val is not None:
                        items.append(val)
                return items
            return obj
        if isinstance(obj, dict):
            return {k: self._resolve(v, base, rel) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self._resolve(v, base, rel) for v in obj]
        return obj

    def _secret_names(self) -> list[str]:
        path = os.path.join(self.root, "secrets.yaml")
        if not os.path.isfile(path):
            return []
        names = []
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    m = re.match(r"^([A-Za-z0-9_\-]+)\s*:", line)
                    if m:
                        names.append(m.group(1))  # só o nome, nunca o valor
        except OSError:
            pass
        return names


def describe_source(val: Any) -> str:
    if isinstance(val, Tagged):
        return repr(val)
    if isinstance(val, dict):
        return f"inline ({len(val)} chave(s))"
    if isinstance(val, list):
        return f"inline ({len(val)} item(ns))"
    if val is None:
        return "habilitado (sem opções)"
    return f"inline: {val}"


def read_config(config_dir: str) -> dict[str, Any]:
    reader = ConfigReader(config_dir)
    result = reader.read()
    for f in result.get("files", []):
        f.pop("_parsed", None)
        f.pop("_raw", None)
    return result
