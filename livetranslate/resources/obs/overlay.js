import { captionLines, createCaptionTimeline, rgba } from './caption.mjs';

(() => {
  const caption = document.getElementById('caption');
  let config = {};
  let generation;
  let hideMotion;
  const lines = [];

  function background(path) {
    return /^\/background\/[A-Za-z0-9_-]+$/.test(path) ? `url("${path}")` : 'none';
  }

  const offsets = {
    slide_left: 'translateX(-100%)', slide_right: 'translateX(100%)',
    slide_up: 'translateY(-100%)', slide_down: 'translateY(100%)',
  };

  function animate(element, type, duration, entering) {
    if (!type || type === 'none' || !(duration > 0)) return null;
    const frames = [{ opacity: 0, transform: offsets[type] || 'none' }, { opacity: 1, transform: 'none' }];
    return element.animate(entering ? frames : frames.reverse(), { duration, easing: 'ease-out' });
  }

  function hide(transition = false) {
    if (!transition) {
      hideMotion?.cancel();
      hideMotion = null;
      caption.hidden = true;
      return;
    }
    if (caption.hidden || hideMotion) return;
    const motion = animate(caption, config.auto_hide_animation, config.auto_hide_duration, false);
    if (!motion) {
      caption.hidden = true;
      return;
    }
    hideMotion = motion;
    motion.finished.then(() => {
      if (hideMotion === motion) hide(false);
    }, () => {});
  }

  function show() {
    hideMotion?.cancel();
    hideMotion = null;
    caption.hidden = false;
  }

  function removeLine(view) {
    view.motion?.cancel();
    view.motion = null;
    view.element.remove();
  }

  function renderLine(view, line, text) {
    const element = view.element;
    Object.assign(element.style, {
      textAlign: line.align,
      fontSize: `${line.font_size}pt`,
      fontFamily: `${CSS.escape(line.font_family || 'sans-serif')}, sans-serif`,
      color: rgba(line.color, line.opacity),
      backgroundImage: background(line.bg_image),
      webkitTextStroke: line.outline_enabled ? `${2 * line.outline_width}px ${line.outline_color}` : '0',
    });
    if (view.text === text) return;
    view.text = text;
    view.motion?.cancel();
    const enter = () => {
      element.textContent = text;
      view.motion = animate(element, line.entry_animation, line.animation_duration, true);
    };
    const exit = !caption.hidden && element.textContent
      ? animate(element, line.exit_animation, line.animation_duration, false)
      : null;
    if (!exit) {
      enter();
      return;
    }
    view.motion = exit;
    exit.finished.then(() => {
      if (view.motion === exit) enter();
    }, () => {});
  }

  function render(rows, hidden) {
    const content = config.lines ? captionLines(rows, config).filter(item => item.text) : [];
    if (!content.length) hide();

    if (!config.lines) return;
    Object.assign(caption.style, {
      gap: `${config.line_spacing}px`,
      borderRadius: `${config.border_radius}px`,
      backgroundColor: rgba(config.bg_color, config.bg_opacity),
      backgroundImage: background(config.bg_image),
    });
    while (lines.length > content.length) removeLine(lines.pop());
    content.forEach(({ line, text }, index) => {
      if (!lines[index]) {
        const element = document.createElement('p');
        element.className = 'line';
        element.dir = 'auto';
        lines[index] = { element };
        caption.append(element);
      }
      renderLine(lines[index], line, text);
    });
    if (!content.length) return;
    if (hidden) hide(true);
    else show();
  }

  const timeline = createCaptionTimeline(render, {key: 'seq'});

  function clear() {
    timeline.clear();
    generation = undefined;
  }

  function receive(event) {
    const {config: next, rows, age, generation: nextGeneration} = JSON.parse(event.data);
    config = next;
    if (generation !== nextGeneration) {
      timeline.clear();
      generation = nextGeneration;
    }
    if (!rows.length) timeline.clear();
    timeline.configure(config, rows, age);
  }

  function connect() {
    const stream = new EventSource('/events');
    stream.addEventListener('snapshot', receive);
    stream.addEventListener('error', () => {
      clear();
      // Retry terminal connection errors. EventSource retries transient ones itself.
      if (stream.readyState === EventSource.CLOSED) setTimeout(connect, 1000);
    });
  }

  connect();
})();
