/* RH en commune — écrit un document Word (.docx) à partir des blocs des trames. */
(function (racine) {
  'use strict';
  const xml = s => String(s).replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"', ENTETE = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n';
  // Les zones vides ressortent en jaune (RG-04).
  function segments(texte, props) {
    return String(texte).split(/(\[À COMPLÉTER : [^\]]+\])/).filter(Boolean).map(s => {
      const rp = (props || '') + (s.startsWith('[À COMPLÉTER') ? '<w:highlight w:val="yellow"/>' : '');
      return s.split('\n').map((l, i) => '<w:r>' + (rp ? '<w:rPr>' + rp + '</w:rPr>' : '') + (i ? '<w:br/>' : '') + '<w:t xml:space="preserve">' + xml(l) + '</w:t></w:r>').join('');
    }).join('');
  }
  const para = (texte, style, props) => '<w:p>' + (style ? '<w:pPr><w:pStyle w:val="' + style + '"/></w:pPr>' : '') + segments(texte, props) + '</w:p>';
  const LARGEUR = 9638;
  function tableau(b) {
    const n = Math.max(b.entetes.length, ...b.rangs.map(r => r.length)), l = (b.largeurs || Array(n).fill(100 / n)).map(x => Math.round(LARGEUR * x / 100));
    const cellule = (t, i, gras, fond) => '<w:tc><w:tcPr><w:tcW w:w="' + l[i] + '" w:type="dxa"/>' + (fond ? '<w:shd w:val="clear" w:color="auto" w:fill="E8F1F6"/>' : '') + '</w:tcPr>' + para(t, 'Cellule', gras ? '<w:b/>' : '') + '</w:tc>';
    const libelles = !b.entetes.length;
    const rang = (r, tete) => '<w:tr><w:trPr><w:cantSplit/>' + (tete ? '<w:tblHeader/>' : '') + '</w:trPr>' + r.map((t, i) => cellule(t, i, tete || (libelles && i === 0), tete || (libelles && i === 0))).join('') + '</w:tr>';
    const bords = ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(x => '<w:' + x + ' w:val="single" w:sz="4" w:space="0" w:color="A9AEC8"/>').join('');
    return '<w:tbl><w:tblPr><w:tblW w:w="' + LARGEUR + '" w:type="dxa"/><w:tblBorders>' + bords + '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="100" w:type="dxa"/><w:right w:w="100" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>' + l.map(x => '<w:gridCol w:w="' + x + '"/>').join('') + '</w:tblGrid>' + (b.entetes.length ? rang(b.entetes, true) : '') + b.rangs.map(r => rang(r, false)).join('') + '</w:tbl>' + '<w:p><w:pPr><w:spacing w:after="60"/></w:pPr></w:p>';
  }
  const corps = b => (b.t === 'h' ? (b.saut ? '<w:p><w:r><w:br w:type="page"/></w:r></w:p>' : '') + para(b.x, 'Heading1') : b.t === 'l' ? b.x.map(x => para(x, 'Liste')).join('') : b.t === 'tab' ? tableau(b) : b.t === 'note' ? para(b.x, 'Note') : para(b.x));
  const style = (id, nom, pp, rp, suite) => '<w:style w:type="paragraph" w:styleId="' + id + '"' + (id === 'Normal' ? ' w:default="1"' : '') + '><w:name w:val="' + nom + '"/>' + (id === 'Normal' ? '' : '<w:basedOn w:val="Normal"/>') + (suite ? '<w:next w:val="Normal"/>' : '') + '<w:pPr>' + pp + '</w:pPr><w:rPr>' + rp + '</w:rPr></w:style>';
  const STYLES = ENTETE + '<w:styles ' + NS + '><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="22"/><w:lang w:val="fr-FR"/></w:rPr></w:rPrDefault></w:docDefaults>'
    + style('Normal', 'Normal', '<w:spacing w:after="120" w:line="269" w:lineRule="auto"/>', '') + style('Title', 'Title', '<w:spacing w:after="200"/>', '<w:b/><w:color w:val="0B4A6F"/><w:sz w:val="36"/>', 1)
    + style('Heading1', 'heading 1', '<w:keepNext/><w:spacing w:before="240" w:after="80"/><w:outlineLvl w:val="0"/>', '<w:b/><w:color w:val="0B4A6F"/><w:sz w:val="26"/>', 1)
    + style('Liste', 'Liste', '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:spacing w:after="60"/>', '') + style('Cellule', 'Cellule', '<w:spacing w:before="40" w:after="40" w:line="240" w:lineRule="auto"/>', '<w:sz w:val="21"/>') + style('Note', 'Note', '<w:spacing w:before="120"/>', '<w:i/>') + '</w:styles>';
  const NUM = ENTETE + '<w:numbering ' + NS + '><w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="•"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="425" w:hanging="283"/></w:pPr></w:lvl></w:abstractNum><w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>';
  const REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', TYPE = 'application/vnd.openxmlformats-officedocument.wordprocessingml.'; // identifiants du format Word, jamais appelés

  // Renvoie les fichiers de l'archive.
  function fichiers(doc, mention) {
    const pied = ENTETE + '<w:ftr ' + NS + '><w:p>' + segments(mention || '', '<w:color w:val="55625C"/><w:sz w:val="16"/>') + '<w:r><w:rPr><w:sz w:val="16"/></w:rPr><w:t xml:space="preserve">   Page </w:t></w:r><w:r><w:rPr><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:rPr><w:sz w:val="16"/></w:rPr><w:instrText>PAGE</w:instrText></w:r><w:r><w:rPr><w:sz w:val="16"/></w:rPr><w:fldChar w:fldCharType="end"/></w:r></w:p></w:ftr>';
    return {
      '[Content_Types].xml': ENTETE + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="' + TYPE + 'document.main+xml"/><Override PartName="/word/styles.xml" ContentType="' + TYPE + 'styles+xml"/><Override PartName="/word/numbering.xml" ContentType="' + TYPE + 'numbering+xml"/><Override PartName="/word/footer1.xml" ContentType="' + TYPE + 'footer+xml"/></Types>',
      '_rels/.rels': ENTETE + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="' + REL + '/officeDocument" Target="word/document.xml"/></Relationships>',
      'word/_rels/document.xml.rels': ENTETE + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="' + REL + '/styles" Target="styles.xml"/><Relationship Id="rId2" Type="' + REL + '/numbering" Target="numbering.xml"/><Relationship Id="rId3" Type="' + REL + '/footer" Target="footer1.xml"/></Relationships>',
      'word/styles.xml': STYLES, 'word/numbering.xml': NUM, 'word/footer1.xml': pied,
      'word/document.xml': ENTETE + '<w:document ' + NS + ' xmlns:r="' + REL + '"><w:body>' + (doc.titre ? para(doc.titre, 'Title') : '') + doc.blocs.map(corps).join('') + '<w:sectPr><w:footerReference w:type="default" r:id="rId3"/><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr></w:body></w:document>',
    };
  }
  const nomFichier = s => String(s).normalize('NFC').replace(/[’']/g, ' ').replace(/[^\p{L}\d ._-]+/gu, ' ').replace(/\s+/g, ' ').trim().slice(0, 90);
  const api = { fichiers, nomFichier };
  racine.RJ = Object.assign(racine.RJ || {}, { word: api });
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
