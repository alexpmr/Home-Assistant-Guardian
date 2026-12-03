"""Lê um QR Code de um PNG com um decodificador independente (zxing-cpp). Só para os testes.

Saída: o texto lido. Código 3 se zxing-cpp/Pillow não estiverem instalados.
"""
import sys

try:
    import zxingcpp
    from PIL import Image
except ImportError:
    sys.exit(3)

found = zxingcpp.read_barcodes(Image.open(sys.argv[1]).convert("L"))
if len(found) != 1:
    sys.exit("esperava 1 QR Code, achei %d" % len(found))
print(found[0].text)
