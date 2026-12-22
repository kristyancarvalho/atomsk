const palettes = {
  light: { background: '#f4f4f2', primaryColor: '#ecece9', primaryTextColor: '#141414', primaryBorderColor: '#0b0b0b', lineColor: '#5f5f5c', secondaryColor: '#e6e6e3', tertiaryColor: '#f4f4f2', noteBkgColor: '#e6e6e3', noteTextColor: '#141414', actorBkg: '#ecece9', actorBorder: '#0b0b0b', signalColor: '#1c1c1c', signalTextColor: '#141414', labelBoxBkgColor: '#ecece9', textColor: '#141414', mainBkg: '#ecece9', nodeBorder: '#0b0b0b', clusterBkg: '#f4f4f2', clusterBorder: '#cfcfcb', edgeLabelBackground: '#f4f4f2' },
  dark: { background: '#101010', primaryColor: '#1c1c1c', primaryTextColor: '#e6e6e3', primaryBorderColor: '#f4f4f2', lineColor: '#a3a3a0', secondaryColor: '#141414', tertiaryColor: '#101010', noteBkgColor: '#333332', noteTextColor: '#e6e6e3', actorBkg: '#1c1c1c', actorBorder: '#f4f4f2', signalColor: '#e6e6e3', signalTextColor: '#e6e6e3', labelBoxBkgColor: '#1c1c1c', textColor: '#e6e6e3', mainBkg: '#1c1c1c', nodeBorder: '#f4f4f2', clusterBkg: '#141414', clusterBorder: '#333332', edgeLabelBackground: '#141414' },
};

let counter = 0;

async function render() {
  const figures = document.querySelectorAll<HTMLElement>('figure.mermaid-diagram');
  if (!figures.length) return;
  const { default: mermaid } = await import('mermaid');
  const theme = document.documentElement.dataset.theme === 'dark' ? 'dark' : 'light';
  mermaid.initialize({ startOnLoad: false, securityLevel: 'strict', theme: 'base', themeVariables: { ...palettes[theme], fontFamily: 'Google Sans Flex Variable, sans-serif' } });
  for (const figure of figures) {
    if (figure.dataset.renderedTheme === theme) continue;
    const source = figure.dataset.source ?? '';
    try {
      const { svg } = await mermaid.render(`mermaid-${++counter}`, source);
      let output = figure.querySelector<HTMLElement>('.mermaid-output');
      if (!output) {
        output = document.createElement('div');
        output.className = 'mermaid-output';
        figure.append(output);
      }
      output.innerHTML = svg;
      figure.dataset.renderedTheme = theme;
      figure.classList.add('is-rendered');
      figure.classList.remove('has-error');
    } catch (error) {
      console.error('Mermaid render failed', error);
      figure.classList.add('has-error');
      figure.dataset.renderedTheme = theme;
    }
  }
}

if (document.querySelector('figure.mermaid-diagram')) {
  render();
  new MutationObserver(() => render()).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
}
