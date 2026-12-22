const palettes = {
  light: { background: '#ecece9', primaryColor: '#d9d9d6', primaryTextColor: '#0b0b0b', primaryBorderColor: '#c4c4c1', lineColor: '#53534f', secondaryColor: '#e3e3e0', tertiaryColor: '#ecece9', noteBkgColor: '#e3e3e0', noteTextColor: '#0b0b0b', actorBkg: '#d9d9d6', actorBorder: '#c4c4c1', signalColor: '#0b0b0b', signalTextColor: '#0b0b0b', labelBoxBkgColor: '#e3e3e0', textColor: '#0b0b0b', mainBkg: '#d9d9d6', nodeBorder: '#c4c4c1', clusterBkg: '#e3e3e0', clusterBorder: '#d9d9d6', edgeLabelBackground: '#ecece9' },
  dark: { background: '#161616', primaryColor: '#242423', primaryTextColor: '#f4f4f2', primaryBorderColor: '#3a3a39', lineColor: '#a3a3a0', secondaryColor: '#1c1c1b', tertiaryColor: '#161616', noteBkgColor: '#242423', noteTextColor: '#f4f4f2', actorBkg: '#242423', actorBorder: '#3a3a39', signalColor: '#f4f4f2', signalTextColor: '#f4f4f2', labelBoxBkgColor: '#1c1c1b', textColor: '#f4f4f2', mainBkg: '#242423', nodeBorder: '#3a3a39', clusterBkg: '#1c1c1b', clusterBorder: '#242423', edgeLabelBackground: '#161616' },
};

let counter = 0;

async function render() {
  const figures = document.querySelectorAll<HTMLElement>('figure.mermaid-diagram');
  if (!figures.length) return;
  const { default: mermaid } = await import('mermaid');
  const theme = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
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
