"""
gerar_docx.py: converte docs/RELATORIO_FINAL.md em docs/RELATORIO_FINAL.docx (Word) com o pandoc.

    .venv/bin/python gerar_docx.py            # recusa sobrescrever um .docx existente
    .venv/bin/python gerar_docx.py --forcar   # sobrescreve (perde edições feitas direto no .docx)

Requer: uv pip install pypandoc_binary  (pandoc embutido, sem instalar no sistema).
Imagens referenciadas no .md são buscadas a partir de docs/. Conferir: abrir o .docx no Word/LibreOffice.

Formatação (modelo gerado aqui a partir do reference.docx padrão do pandoc):
A4, margens 3 cm (sup./esq.) e 2 cm (inf./dir.); Times New Roman 12; texto justificado, entrelinha 1,5,
recuo de 1,25 cm na primeira linha; títulos em preto; figuras, legendas e tabelas centralizadas;
tabelas em 10 pt com linhas só no topo, sob o cabeçalho e no fim; número de página no rodapé.
Sumário: campo TOC no lugar do marcador @@SUMARIO@@ do .md. Se houver LibreOffice (soffice) e pdftotext, o
sumário já sai preenchido com as páginas (o .docx é renderizado uma vez em PDF para achar cada título);
senão, fica um aviso para atualizar o campo no Word (F9). Em ambos os casos o campo continua atualizável.
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import pypandoc

RAIZ = Path(__file__).resolve().parent
ENTRADA = RAIZ / "docs/RELATORIO_FINAL.md"
SAIDA = RAIZ / "docs/RELATORIO_FINAL.docx"

FONTE = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman"/>'
PRETO = '<w:color w:val="000000"/>'


def estilo(sid, nome, base, ppr="", rpr="", extra="", tipo="paragraph"):
    return (f'<w:style w:type="{tipo}" w:customStyle="1" w:styleId="{sid}"><w:name w:val="{nome}"/>'
            f'<w:basedOn w:val="{base}"/>{extra}<w:qFormat/><w:pPr>{ppr}</w:pPr><w:rPr>{rpr}</w:rPr></w:style>')


ESTILOS = {
    "Normal": '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
              '<w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr>'
              f'<w:rPr>{FONTE}<w:sz w:val="24"/><w:szCs w:val="24"/><w:lang w:val="pt-BR"/></w:rPr></w:style>',
    "BodyText": estilo("BodyText", "Body Text", "Normal",
                       '<w:spacing w:before="0" w:after="120" w:line="360" w:lineRule="auto"/>'
                       '<w:ind w:firstLine="709"/><w:jc w:val="both"/>'),
    "FirstParagraph": estilo("FirstParagraph", "First Paragraph", "BodyText", extra='<w:next w:val="BodyText"/>'),
    # listas (o pandoc usa Compact nos itens); nas tabelas é trocado por TabelaTexto
    "Compact": estilo("Compact", "Compact", "BodyText",
                      '<w:spacing w:before="0" w:after="60" w:line="360" w:lineRule="auto"/><w:ind w:firstLine="0"/>'),
    "Heading1": estilo("Heading1", "heading 1", "Normal",
                       '<w:keepNext/><w:keepLines/><w:spacing w:before="0" w:after="240"/><w:jc w:val="center"/>'
                       '<w:outlineLvl w:val="0"/>', f'<w:b/>{PRETO}<w:sz w:val="32"/><w:szCs w:val="32"/>',
                       '<w:next w:val="BodyText"/>'),
    "Heading2": estilo("Heading2", "heading 2", "Normal",
                       '<w:keepNext/><w:keepLines/><w:spacing w:before="360" w:after="120"/><w:outlineLvl w:val="1"/>',
                       f'<w:b/>{PRETO}<w:sz w:val="28"/><w:szCs w:val="28"/>', '<w:next w:val="BodyText"/>'),
    "Heading3": estilo("Heading3", "heading 3", "Normal",
                       '<w:keepNext/><w:keepLines/><w:spacing w:before="240" w:after="120"/><w:outlineLvl w:val="2"/>',
                       f'<w:b/>{PRETO}<w:sz w:val="24"/><w:szCs w:val="24"/>', '<w:next w:val="BodyText"/>'),
    "Figure": estilo("Figure", "Figure", "Normal", '<w:spacing w:before="120" w:after="60"/><w:jc w:val="center"/>'),
    "CaptionedFigure": estilo("CaptionedFigure", "Captioned Figure", "Figure", '<w:keepNext/>'),
    "ImageCaption": estilo("ImageCaption", "Image Caption", "Normal",
                           '<w:spacing w:before="0" w:after="240"/><w:ind w:left="567" w:right="567"/><w:jc w:val="center"/>',
                           '<w:i w:val="0"/><w:sz w:val="20"/><w:szCs w:val="20"/>'),
    # título da tabela (ABNT: acima da tabela, "Tabela N. ..."); vem da linha "Table: ..." do .md
    "TableCaption": estilo("TableCaption", "Table Caption", "Normal",
                           '<w:keepNext/><w:spacing w:before="240" w:after="60"/><w:jc w:val="center"/>',
                           '<w:i w:val="0"/><w:sz w:val="20"/><w:szCs w:val="20"/>'),
    "TOCHeading": estilo("TOCHeading", "TOC Heading", "Heading2", '<w:pageBreakBefore/><w:jc w:val="center"/><w:outlineLvl w:val="9"/>',
                         extra='<w:next w:val="BodyText"/>'),
    "Table": '<w:style w:type="table" w:default="1" w:styleId="Table"><w:name w:val="Table"/>'
             '<w:basedOn w:val="TableNormal"/><w:qFormat/><w:tblPr><w:jc w:val="center"/>'
             '<w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
             '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/></w:tblBorders>'
             '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
             '<w:bottom w:w="40" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr>'
             '<w:tblStylePr w:type="firstRow"><w:rPr><w:b/></w:rPr><w:tcPr><w:tcBorders>'
             '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tcBorders>'
             '<w:vAlign w:val="bottom"/></w:tcPr></w:tblStylePr></w:style>',
}
NOVOS = [estilo("TabelaTexto", "Tabela Texto", "Normal", '<w:spacing w:before="0" w:after="0"/>',
                '<w:sz w:val="20"/><w:szCs w:val="20"/>'),
         # fonte da tabela (ABNT: abaixo da tabela); no .md, ::: {custom-style="FonteTabela"}
         estilo("FonteTabela", "FonteTabela", "Normal", '<w:spacing w:before="60" w:after="240"/><w:jc w:val="center"/>',
                '<w:sz w:val="20"/><w:szCs w:val="20"/>'),
         estilo("Cabecalho", "Cabecalho", "Normal", '<w:spacing w:before="0" w:after="240" w:line="300" w:lineRule="auto"/>'),
         estilo("TOC2", "toc 2", "Normal", '<w:spacing w:before="0" w:after="80"/>'),
         estilo("TOC3", "toc 3", "Normal", '<w:spacing w:before="0" w:after="40"/><w:ind w:left="397"/>')]
LARGURA = 11906 - 1701 - 1134  # área útil da página, em twips (posição da tabulação do número de página)

RODAPE = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
          '<w:p><w:pPr><w:jc w:val="right"/></w:pPr><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
          '<w:r><w:instrText xml:space="preserve"> PAGE </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r>'
          '<w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>')
SECAO = ('<w:sectPr><w:footerReference w:type="default" r:id="rIdRodape"/>'
         '<w:pgSz w:w="11906" w:h="16838"/>'
         '<w:pgMar w:top="1701" w:right="1134" w:bottom="1134" w:left="1701" w:header="709" w:footer="567" w:gutter="0"/>'
         '</w:sectPr>')


def modelo(destino):
    """reference.docx do pandoc com os estilos acima, margens A4 e rodapé com número de página."""
    padrao = destino.with_name("padrao.docx")
    subprocess.run([pypandoc.get_pandoc_path(), "-o", str(padrao), "--print-default-data-file", "reference.docx"],
                   check=True)
    with zipfile.ZipFile(padrao) as zi, zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            dados = zi.read(item.filename)
            if item.filename == "word/styles.xml":
                s = dados.decode()
                s = re.sub(r'<w:lang [^>]*/>', '<w:lang w:val="pt-BR"/>', s)
                for sid, xml in ESTILOS.items():
                    s, n = re.subn(rf'<w:style [^>]*w:styleId="{sid}"[^>]*>.*?</w:style>', lambda m: xml, s,
                                   count=1, flags=re.S)
                    if not n:
                        s = s.replace("</w:styles>", xml + "</w:styles>")
                s = s.replace("</w:styles>", "".join(NOVOS) + "</w:styles>")
                dados = s.encode()
            elif item.filename == "word/document.xml":
                dados = re.sub(r"<w:sectPr>.*?</w:sectPr>", SECAO, dados.decode(), flags=re.S).encode()
            elif item.filename == "word/_rels/document.xml.rels":
                dados = dados.decode().replace(
                    "</Relationships>",
                    '<Relationship Id="rIdRodape" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
                    'relationships/footer" Target="footer1.xml"/></Relationships>').encode()
            elif item.filename == "[Content_Types].xml":
                dados = dados.decode().replace(
                    "</Types>", '<Override PartName="/word/footer1.xml" ContentType="application/'
                    'vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>').encode()
            zo.writestr(item, dados)
        zo.writestr("word/footer1.xml", RODAPE)


def editar_documento(docx, funcao):
    tmp = docx.with_suffix(".tmp")
    with zipfile.ZipFile(docx) as zi, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
        for item in zi.infolist():
            dados = zi.read(item.filename)
            if item.filename == "word/document.xml":
                dados = funcao(dados.decode()).encode()
            zo.writestr(item, dados)
    tmp.replace(docx)


def texto(xml):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", xml).replace("\u200b", "")).strip()


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def titulos(doc):
    """(nível, texto) dos títulos de seção (Heading2) e subseção (Heading3) depois do sumário, na ordem."""
    doc = doc[doc.find("@@SUMARIO@@"):]
    return [(int(m.group(1)), texto(m.group(2))) for m in
            re.finditer(r'<w:p>(?:(?!</w:p>).)*?<w:pStyle w:val="Heading([23])"\s*/>(.*?)</w:p>', doc, re.S)]


def sumario(lista, paginas):
    p = ['<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>Sumário</w:t></w:r></w:p>',
         '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
         '<w:r><w:instrText xml:space="preserve"> TOC \\o "2-3" \\h \\z \\u </w:instrText></w:r>'
         '<w:r><w:fldChar w:fldCharType="separate"/></w:r></w:p>']
    if paginas is None:
        p.append('<w:p><w:r><w:t>Atualize o sumário (no Word: clicar aqui e F9).</w:t></w:r></w:p>')
    else:
        for (nivel, t), pg in zip(lista, paginas):
            negrito = "<w:rPr><w:b/></w:rPr>" if nivel == 2 else ""
            p.append(f'<w:p><w:pPr><w:pStyle w:val="TOC{nivel}"/><w:tabs><w:tab w:val="right" w:leader="dot" '
                     f'w:pos="{LARGURA}"/></w:tabs></w:pPr><w:r>{negrito}<w:t xml:space="preserve">{esc(t)}</w:t></w:r>'
                     f'<w:r><w:tab/></w:r><w:r>{negrito}<w:t>{pg}</w:t></w:r></w:p>')
    p.append('<w:p><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')
    p.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
    return "".join(p)


def ajustar(doc, paginas=None):
    # tabelas: texto em 10 pt e um respiro depois de cada uma
    doc = re.sub(r"<w:tbl>.*?</w:tbl>",
                 lambda m: re.sub(r'<w:pStyle w:val="(Compact|BodyText|FirstParagraph)"\s*/>',
                                  '<w:pStyle w:val="TabelaTexto"/>', m.group(0)), doc, flags=re.S)
    doc = doc.replace("</w:tbl>", '</w:tbl><w:p><w:pPr><w:spacing w:before="0" w:after="0" w:line="240" '
                                  'w:lineRule="auto"/><w:rPr><w:sz w:val="12"/></w:rPr></w:pPr></w:p>')
    # código em linha (caminhos de arquivo): permite quebrar a linha depois de / e _ (espaço de largura zero)
    doc = re.sub(r'(<w:rStyle w:val="VerbatimChar"\s*/>.*?<w:t[^>]*>)(.*?)(</w:t>)',
                 lambda m: m.group(1) + re.sub(r"([/_])", "\\1\u200b", m.group(2)) + m.group(3), doc, flags=re.S)
    marcador = re.search(r"<w:p>(?:(?!<w:p>).)*?@@SUMARIO@@.*?</w:p>", doc, re.S)
    if marcador:
        doc = doc[:marcador.start()] + sumario(titulos(doc), paginas) + doc[marcador.end():]
    return doc


def paginas_dos_titulos(docx, lista):
    """Renderiza o .docx em PDF com o LibreOffice e acha a página de cada título, em ordem."""
    if not (shutil.which("soffice") and shutil.which("pdftotext")):
        return None
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", d, str(docx)],
                       check=True, capture_output=True)
        pdf = Path(d) / (docx.stem + ".pdf")
        txt = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, text=True).stdout
    # ignora as linhas do próprio sumário (pontilhado), senão todo título "aparece" na página dele
    folhas = [re.sub(r"\s+", " ", "\n".join(l for l in f.replace("\u200b", "").splitlines() if "....." not in l))
              for f in txt.split("\f")]
    paginas, i = [], 2  # o título não pode estar antes da página do sumário
    for _, t in lista:
        while i <= len(folhas) and t not in folhas[i - 1]:
            i += 1
        if i > len(folhas):
            return None
        paginas.append(i)
    return paginas


if SAIDA.exists() and "--forcar" not in sys.argv:
    sys.exit(f"{SAIDA.name} já existe e pode ter edições feitas no Word. Para sobrescrever: --forcar")
with tempfile.TemporaryDirectory() as d:
    ref = Path(d) / "modelo.docx"
    modelo(ref)
    pypandoc.convert_file(str(ENTRADA), "docx", outputfile=str(SAIDA),
                          extra_args=[f"--resource-path={RAIZ / 'docs'}", f"--reference-doc={ref}",
                                      "-M", "lang=pt-BR"])
    bruto = Path(d) / "bruto.docx"
    shutil.copy(SAIDA, bruto)
    with zipfile.ZipFile(bruto) as z:
        lista = titulos(z.read("word/document.xml").decode())
    # 1ª passada: sumário completo com páginas provisórias, só para medir onde cai cada título
    editar_documento(SAIDA, lambda doc: ajustar(doc, ["00"] * len(lista)))
    pags = paginas_dos_titulos(SAIDA, lista)
    shutil.copy(bruto, SAIDA)  # 2ª passada: mesmo sumário, com as páginas medidas (ou o aviso para F9)
    editar_documento(SAIDA, lambda doc: ajustar(doc, pags))
    print("Sumário:", "preenchido" if pags else "a atualizar no Word (F9)")
print(f"Gerado {SAIDA} ({SAIDA.stat().st_size / 1024:.0f} KB)")
