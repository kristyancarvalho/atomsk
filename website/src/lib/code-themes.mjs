const build = (name, type, colors) => ({
  name,
  type,
  colors: { 'editor.background': colors.background, 'editor.foreground': colors.base },
  tokenColors: [
    { settings: { foreground: colors.base } },
    { scope: ['comment', 'punctuation.definition.comment'], settings: { foreground: colors.quiet, fontStyle: 'italic' } },
    { scope: ['string', 'string.quoted', 'punctuation.definition.string'], settings: { foreground: colors.soft } },
    { scope: ['keyword', 'storage', 'storage.type', 'keyword.control', 'keyword.operator.new', 'entity.name.tag', 'support.type.property-name.json'], settings: { foreground: colors.strong, fontStyle: 'bold' } },
    { scope: ['constant', 'constant.numeric', 'constant.language', 'support.constant', 'variable.other.constant'], settings: { foreground: colors.strong, fontStyle: 'italic' } },
    { scope: ['entity.name.function', 'support.function', 'meta.function-call', 'entity.name.type', 'entity.name.class'], settings: { foreground: colors.strong } },
    { scope: ['variable.parameter', 'entity.other.attribute-name', 'meta.object-literal.key', 'support.type.property-name'], settings: { foreground: colors.soft, fontStyle: 'italic' } },
    { scope: ['punctuation', 'meta.brace', 'keyword.operator', 'punctuation.separator'], settings: { foreground: colors.muted } },
    { scope: ['markup.heading', 'entity.name.section'], settings: { foreground: colors.strong, fontStyle: 'bold' } },
    { scope: ['markup.inline.raw', 'markup.fenced_code'], settings: { foreground: colors.soft } },
  ],
});

export const atomskDark = build('atomsk-dark', 'dark', { background: '#161616', base: '#e6e6e3', strong: '#ffffff', soft: '#c4c4c0', muted: '#9a9a96', quiet: '#7d7d79' });
export const atomskLight = build('atomsk-light', 'light', { background: '#ecece9', base: '#1c1c1b', strong: '#000000', soft: '#454542', muted: '#63635f', quiet: '#767672' });
