"""build.py - genereaza toate planse(le): JSON EasyEDA, PDF, SVG, PNG de verificare."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import render

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_EE = os.path.join(ROOT, "easyeda")
OUT_PDF = os.path.join(ROOT, "scheme-pdf")
OUT_PRE = os.path.join(ROOT, "preview")

META = {
    "name": "Bolosin Emanuel",
    "group": "CTI RO III, 1.1 TI",
    "date": "15.12.2025",
}


def main(which=None, png_scale=1.3):
    for d in (OUT_EE, OUT_PDF, OUT_PRE):
        os.makedirs(d, exist_ok=True)

    import sheet1_cpu
    mods = {"1": sheet1_cpu}
    try:
        import sheet2_memorie
        mods["2"] = sheet2_memorie
    except ImportError:
        pass
    try:
        import sheet3_serial
        mods["3"] = sheet3_serial
    except ImportError:
        pass
    try:
        import sheet4_io
        mods["4"] = sheet4_io
    except ImportError:
        pass
    try:
        import sheet5_afisaj
        mods["5"] = sheet5_afisaj
    except ImportError:
        pass

    sheets = []
    keys = sorted(mods) if which is None else [which]
    for k in keys:
        sh = mods[k].build(META)
        print("=" * 70)
        probs, unconn = sh.check()
        bad = sh.check_overlaps()
        sheets.append(sh)
        sh.write_easyeda(os.path.join(OUT_EE, f"{sh.fname}.json"))
        sh.write_easyeda_raw(os.path.join(OUT_EE, f"{sh.fname}-raw.json"))
        sh.write_svg(os.path.join(OUT_PRE, f"{sh.fname}.svg"))
        render.write_pdf(os.path.join(OUT_PDF, f"{sh.fname}.pdf"), [sh])
        render.write_png(os.path.join(OUT_PRE, f"{sh.fname}.png"), sh, scale=png_scale)

    if len(sheets) > 1:
        render.write_pdf(os.path.join(OUT_PDF, "Scheme-Microsistem-8086.pdf"), sheets)
        doc = {"schematics": [{"docType": 1, "title": s.title, "description": "",
                               "dataStr": s.easyeda_doc()} for s in sheets]}
        with open(os.path.join(OUT_EE, "Microsistem-8086-EasyEDA.json"), "w",
                  encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False)
    print("gata.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
