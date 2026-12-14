"""
make_docx.py - converteste documentul Markdown al proiectului intr-un fisier
.docx editabil (fara biblioteci externe), cu titluri, tabele, listari de cod
si schemele incluse ca anexe.
"""
import os
import re
import struct
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD = os.path.join(ROOT, "doc", "Proiect-Microsistem-8086.md")
OUT = os.path.join(ROOT, "doc", "Proiect-Microsistem-8086.docx")
IMG_DIR = os.path.join(ROOT, "preview")
IMAGES = [
    ("Anexa 1 - Unitatea centrala", "1-unitate-centrala.png"),
    ("Anexa 2 - Conectarea memoriilor", "2-memorie.png"),
    ("Anexa 3 - Interfata seriala si decodificarea I/O", "3-interfata-seriala.png"),
    ("Anexa 4 - Interfata paralela, tastatura si led-urile", "4-interfata-paralela.png"),
    ("Anexa 5 - Modulul de afisare cu 6 ranguri", "5-afisaj.png"),
]

NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" '
      'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"')


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def inline(s):
    """**bold**, *italic*, `cod` -> runuri Word"""
    s = s.replace("&lt;", "<").replace("&gt;", ">")
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", s):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            out.append(f'<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">'
                       f'{esc(part[2:-2])}</w:t></w:r>')
        elif part.startswith("`") and part.endswith("`"):
            out.append(f'<w:r><w:rPr><w:rFonts w:ascii="Consolas" '
                       f'w:hAnsi="Consolas"/><w:sz w:val="19"/></w:rPr>'
                       f'<w:t xml:space="preserve">{esc(part[1:-1])}</w:t></w:r>')
        else:
            out.append(f'<w:r><w:t xml:space="preserve">{esc(part)}</w:t></w:r>')
    return "".join(out)


def para(text, style=None, align=None):
    pr = "<w:pPr>"
    if style:
        pr += f'<w:pStyle w:val="{style}"/>'
    if align:
        pr += f'<w:jc w:val="{align}"/>'
    pr += "</w:pPr>"
    return f"<w:p>{pr}{inline(text)}</w:p>"


def code_block(lines):
    out = []
    for ln in lines:
        out.append(
            '<w:p><w:pPr><w:pStyle w:val="Cod"/></w:pPr>'
            f'<w:r><w:t xml:space="preserve">{esc(ln) if ln else ""}</w:t></w:r></w:p>')
    return "".join(out)


def table(rows):
    w = 9000 // max(1, len(rows[0]))
    xml = ['<w:tbl><w:tblPr><w:tblStyle w:val="Grila"/>'
           '<w:tblW w:w="5000" w:type="pct"/>'
           '<w:tblBorders>'
           + "".join(f'<w:{s} w:val="single" w:sz="4" w:color="808080"/>'
                     for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
           + '</w:tblBorders></w:tblPr><w:tblGrid>'
           + f'<w:gridCol w:w="{w}"/>' * len(rows[0]) + '</w:tblGrid>']
    for i, row in enumerate(rows):
        xml.append("<w:tr>")
        for cell in row:
            body = inline(f"**{cell}**" if i == 0 else cell)
            xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/></w:tcPr>'
                       f'<w:p><w:pPr><w:pStyle w:val="Tabel"/></w:pPr>{body}</w:p></w:tc>')
        xml.append("</w:tr>")
    xml.append("</w:tbl><w:p/>")
    return "".join(xml)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(26)
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def image(rid, path, width_in=6.6):
    w, h = png_size(path)
    cx = int(width_in * 914400)
    cy = int(cx * h / w)
    return (f'<w:p><w:pPr><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{rid}" '
            f'name="Imagine{rid}"/><a:graphic><a:graphicData '
            f'uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{rid}" name="img{rid}.png"/>'
            f'<pic:cNvPicPr/></pic:nvPicPr><pic:blipFill>'
            f'<a:blip r:embed="rId{rid}"/><a:stretch><a:fillRect/></a:stretch>'
            f'</pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/>'
            f'<a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            f'</pic:pic></a:graphicData></a:graphic></wp:inline>'
            f'</w:drawing></w:r></w:p>')


PAGE_BREAK = ('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')


def md_to_body(md):
    body = []
    lines = md.split("\n")
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.strip() == "---":
            body.append(PAGE_BREAK)
            i += 1
            continue
        if ln.startswith("```"):
            buf = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            body.append(code_block(buf))
            continue
        if ln.startswith("|") and i + 1 < len(lines) and set(
                lines[i + 1].replace("|", "").replace(" ", "")) <= {"-", ":"}:
            rows = []
            header = [c.strip() for c in ln.strip().strip("|").split("|")]
            rows.append(header)
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in
                             lines[i].strip().strip("|").split("|")])
                i += 1
            body.append(table(rows))
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", ln)
        if m:
            lvl = len(m.group(1))
            body.append(para(m.group(2), f"Titlu{lvl}"))
            i += 1
            continue
        if ln.startswith("- "):
            body.append(para(ln[2:], "Lista"))
            i += 1
            continue
        if ln.strip() == "":
            i += 1
            continue
        # paragraf (reuneste randurile consecutive)
        buf = [ln.strip()]
        i += 1
        while (i < len(lines) and lines[i].strip() and
               not lines[i].startswith(("#", "|", "- ", "```")) and
               lines[i].strip() != "---"):
            buf.append(lines[i].strip())
            i += 1
        body.append(para(" ".join(buf)))
    return "".join(body)


STYLES = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles {NS}>
  <w:docDefaults><w:rPrDefault><w:rPr>
    <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:sz w:val="22"/>
    <w:lang w:val="ro-RO"/></w:rPr></w:rPrDefault>
    <w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="276"
      w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:styleId="Titlu1"><w:name w:val="heading 1"/>
    <w:pPr><w:keepNext/><w:spacing w:before="320" w:after="160"/>
      <w:jc w:val="left"/><w:outlineLvl w:val="0"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="1F3864"/><w:sz w:val="34"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Titlu2"><w:name w:val="heading 2"/>
    <w:pPr><w:keepNext/><w:spacing w:before="280" w:after="140"/>
      <w:jc w:val="left"/><w:outlineLvl w:val="1"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="2E5496"/><w:sz w:val="28"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Titlu3"><w:name w:val="heading 3"/>
    <w:pPr><w:keepNext/><w:spacing w:before="240" w:after="120"/>
      <w:jc w:val="left"/><w:outlineLvl w:val="2"/></w:pPr>
    <w:rPr><w:b/><w:color w:val="2E5496"/><w:sz w:val="25"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Titlu4"><w:name w:val="heading 4"/>
    <w:pPr><w:keepNext/><w:jc w:val="left"/></w:pPr>
    <w:rPr><w:b/><w:i/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Cod"><w:name w:val="Cod"/>
    <w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/>
      <w:ind w:left="240"/><w:jc w:val="left"/></w:pPr>
    <w:rPr><w:rFonts w:ascii="Consolas" w:hAnsi="Consolas"/>
      <w:sz w:val="17"/></w:rPr></w:style>
  <w:style w:type="paragraph" w:styleId="Lista"><w:name w:val="Lista"/>
    <w:pPr><w:spacing w:after="60"/><w:ind w:left="360" w:hanging="180"/>
    </w:pPr></w:style>
  <w:style w:type="paragraph" w:styleId="Tabel"><w:name w:val="Tabel"/>
    <w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/>
      <w:jc w:val="left"/></w:pPr><w:rPr><w:sz w:val="19"/></w:rPr></w:style>
</w:styles>'''


def main():
    md = open(MD, encoding="utf-8").read()
    # lista cu "- " dupa liniile de tabel ramane paragraf normal
    body = md_to_body(md)

    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            '<Relationships xmlns="http://schemas.openxmlformats.org/'
            'package/2006/relationships">',
            '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org'
            '/officeDocument/2006/relationships/styles" Target="styles.xml"/>']
    media = []
    annex = [PAGE_BREAK, para("Anexe – schemele electrice", "Titlu1"),
             para("Schemele sunt desenate in EasyEDA, cu fire trase intre pini. "
                  "Versiunile la scara (format A3, pentru tiparire) se gasesc in "
                  "directorul scheme-pdf.")]
    rid = 10
    for title, fname in IMAGES:
        path = os.path.join(IMG_DIR, fname)
        if not os.path.exists(path):
            continue
        rels.append(f'<Relationship Id="rId{rid}" Type="http://schemas.'
                    f'openxmlformats.org/officeDocument/2006/relationships/image"'
                    f' Target="media/img{rid}.png"/>')
        media.append((f"word/media/img{rid}.png", open(path, "rb").read()))
        annex.append(para(title, "Titlu2"))
        annex.append(image(rid, path))
        rid += 1
    rels.append("</Relationships>")

    document = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<w:document {NS}><w:body>{body}{"".join(annex)}'
                f'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
                f'<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" '
                f'w:left="1418" w:header="708" w:footer="708"/></w:sectPr>'
                f'</w:body></w:document>')

    ct = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
          'content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats'
          '-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
          '<Default Extension="png" ContentType="image/png"/>'
          '<Override PartName="/word/document.xml" ContentType="application/vnd.'
          'openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
          '<Override PartName="/word/styles.xml" ContentType="application/vnd.'
          'openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
          '</Types>')
    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/'
                 'package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org'
                 '/officeDocument/2006/relationships/officeDocument" '
                 'Target="word/document.xml"/></Relationships>')

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("word/document.xml", document)
        z.writestr("word/styles.xml", STYLES)
        z.writestr("word/_rels/document.xml.rels", "".join(rels))
        for name, data in media:
            z.writestr(name, data)
    print("scris:", OUT, os.path.getsize(OUT), "octeti")


if __name__ == "__main__":
    main()
