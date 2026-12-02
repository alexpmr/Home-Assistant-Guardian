# Graph Report - home-assistant-guardian  (2026-12-02)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 515 nodes · 927 edges · 17 communities (16 shown, 1 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 29 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `457a11c0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16

## God Nodes (most connected - your core abstractions)
1. `Analyzer` - 45 edges
2. `tr()` - 25 edges
3. `write_reports()` - 21 edges
4. `Collector` - 17 edges
5. `GuardianApp` - 14 edges
6. `Action` - 14 edges
7. `analyze_logs()` - 13 edges
8. `options` - 13 edges
9. `schema` - 13 edges
10. `configuration` - 13 edges

## Surprising Connections (you probably didn't know these)
- `result()` --uses--> `Analyzer`  [INFERRED]
  tests/test_guardian.py → guardian/rootfs/app/guardian/analyzer.py
- `_run()` --uses--> `Analyzer`  [INFERRED]
  tests/test_guardian.py → guardian/rootfs/app/guardian/analyzer.py
- `test_bad_token_reports_error()` --uses--> `Analyzer`  [INFERRED]
  tests/test_guardian.py → guardian/rootfs/app/guardian/analyzer.py
- `_collect()` --uses--> `Collector`  [INFERRED]
  tests/test_guardian.py → guardian/rootfs/app/guardian/collector.py
- `test_yaml_config_documents_includes_and_redacts()` --calls--> `read_config()`  [EXTRACTED]
  tests/test_guardian.py → guardian/rootfs/app/guardian/yaml_config.py

## Import Cycles
- None detected.

## Communities (17 total, 1 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.08
Nodes (5): Analyzer, Finding, _parse_dt(), _walk_entity_ids(), parse_log_lines()

### Community 1 - "Community 1"
Cohesion: 0.08
Nodes (10): find_token(), build_config_zip(), resolve(), set_lang(), GuardianApp, load_options(), main(), serve() (+2 more)

### Community 2 - "Community 2"
Cohesion: 0.04
Nodes (44): arch, boot, description, hassio_api, hassio_role, homeassistant_api, ingress, ingress_port (+36 more)

### Community 3 - "Community 3"
Cohesion: 0.07
Nodes (22): Action, call_service(), delete_entry(), hacs_remove(), ignore_repair(), reload_entry(), remove_entities(), remove_entity() (+14 more)

### Community 4 - "Community 4"
Cohesion: 0.11
Nodes (26): _balanced(), _compile(), tr(), translate_doc(), blocks(), translate_result(), _a(), build_document() (+18 more)

### Community 5 - "Community 5"
Cohesion: 0.09
Nodes (24): Options, write_reports(), _collect(), _finding(), result(), _run(), snapshot(), test_duplicate_automation_ids() (+16 more)

### Community 6 - "Community 6"
Cohesion: 0.11
Nodes (18): anchor_repeats(), diagnose(), duplicate_ids(), _errors_from_logs(), explain(), _yaml_index(), analyze_logs(), classify() (+10 more)

### Community 7 - "Community 7"
Cohesion: 0.06
Nodes (33): name, name, configuration, backup_max_age_days, battery_threshold, include_automation_details, include_entity_list, language (+25 more)

### Community 8 - "Community 8"
Cohesion: 0.06
Nodes (33): automation, default_config, domains, homeassistant, latitude, longitude, name, packages (+25 more)

### Community 9 - "Community 9"
Cohesion: 0.06
Nodes (32): name, name, configuration, backup_max_age_days, battery_threshold, include_automation_details, include_entity_list, language (+24 more)

### Community 10 - "Community 10"
Cohesion: 0.13
Nodes (8): execute(), Collector, addon_info(), fetch(), HAWebSocket, WSError, test_bad_token_reports_error(), run()

### Community 11 - "Community 11"
Cohesion: 0.12
Nodes (8): ConfigReader, describe_source(), _Loader, read_config(), redact_text(), _tag_constructor(), Tagged, to_plain()

### Community 12 - "Community 12"
Cohesion: 0.11
Nodes (18): action, target, automation, actions, alias, id, triggers, input_boolean (+10 more)

### Community 13 - "Community 13"
Cohesion: 0.12
Nodes (17): runs-on, steps, jobs, build, tests, name, on, pull_request (+9 more)

### Community 14 - "Community 14"
Cohesion: 0.19
Nodes (8): _authorized(), iso(), make_app(), st(), supervisor_handler(), websocket_handler(), test_panel_runs_actions_and_exports(), run()

### Community 15 - "Community 15"
Cohesion: 0.50
Nodes (3): maintainer, name, url

## Knowledge Gaps
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Analyzer` connect `Community 0` to `Community 1`, `Community 10`, `Community 3`, `Community 5`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `Analyzer` (e.g. with `result()` and `_run()`) actually correct?**
  _`Analyzer` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.083710407239819 - nodes in this community are weakly interconnected._
- **Why does `Collector` connect `Community 10` to `Community 1`, `Community 5`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `write_reports()` (e.g. with `.scan()` and `Options`) actually correct?**
  _`write_reports()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.08484848484848485 - nodes in this community are weakly interconnected._
- **Why does `write_reports()` connect `Community 5` to `Community 0`, `Community 1`, `Community 3`, `Community 4`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._