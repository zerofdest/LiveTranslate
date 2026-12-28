(() => {
  const caption = document.getElementById('caption');
  let config = {};
  let available = [];
  let shown = [];
  let arrival = 0;
  let shownAt = 0;
  let queued = false;
  let holdTimer;
  let hideTimer;
  let hideMotion;
  const lines = [];

  function lineText(row, line) {
    if (row.original_only) {
      const enabled = config.lines.filter(item => item.enabled);
      const selected = enabled.find(item => item.type === 'original')
        || enabled.find(item => item.type === 'primary_translation') || enabled[0];
      return line === selected ? row.text || '' : '';
    }
    if (line.type === 'original') return row.text || '';
    if (line.type === 'primary_translation') {
      return [row.translations?.[''], row.diagnostics].filter(Boolean).join(' ');
    }
    if (line.type === 'translation' && line.lang) return row.translations?.[line.lang] || '';
    return '';
  }

  function holdTime(row) {
    const lengths = config.lines.filter(line => line.enabled && line.type !== 'original')
      .map(line => Array.from(lineText(row, line)).length);
    const count = Math.max(0, ...lengths);
    if (count < config.translation_length_threshold_1) return config.min_display_ms_short;
    if (count < config.translation_length_threshold_2) return config.min_display_ms_medium;
    return config.min_display_ms_long;
  }

  function rgba(color, opacity) {
    if (!/^#[0-9a-f]{6}$/i.test(color)) return 'transparent';
    const alpha = Math.max(0, Math.min(255, Math.round(opacity)));
    return color + alpha.toString(16).padStart(2, '0');
  }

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

  function render() {
    clearTimeout(hideTimer);
    const content = config.lines.filter(line => line.enabled)
      .map(line => ({ line, text: shown.map(row => lineText(row, line)).filter(Boolean).join(' | ') }))
      .filter(item => item.text);
    const remaining = config.auto_hide_timeout * 1000 - (performance.now() - shownAt);
    const visible = content.length && (!config.auto_hide_timeout || remaining > 0);
    if (!visible) hide();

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
    if (!visible) return;
    show();
    if (config.auto_hide_timeout > 0) hideTimer = setTimeout(() => hide(true), Math.ceil(remaining));
  }

  function clear() {
    clearTimeout(holdTimer);
    clearTimeout(hideTimer);
    available = [];
    shown = [];
    arrival = 0;
    shownAt = 0;
    queued = false;
    hide();
    while (lines.length) removeLine(lines.pop());
  }

  function refresh() {
    clearTimeout(holdTimer);
    const newest = available.at(-1);
    const previous = shown.at(-1);
    const limit = Math.max(1, config.sentences);
    const holdEnabled = [config.min_display_ms_short, config.min_display_ms_medium, config.min_display_ms_long]
      .some(time => time > 0);
    shown = shown.slice(-limit);

    if (!previous) {
      shown = available.slice(-limit);
      shownAt = arrival;
    } else if (previous.seq !== newest.seq) {
      const now = performance.now();
      const wait = holdTime(previous) - (now - shownAt);
      if (wait > 0) {
        queued = true;
        holdTimer = setTimeout(refresh, Math.ceil(wait));
      } else {
        // Keep displayed history and take only the newest caption from each wait.
        shown = holdEnabled ? [...shown, newest].slice(-limit) : available.slice(-limit);
        shownAt = queued ? now : arrival;
        queued = false;
      }
    } else if (!holdEnabled) {
      shown = available.slice(-limit);
    }
    render();
  }

  function receive(event) {
    const { config: next, rows, updates = [], age } = JSON.parse(event.data);
    config = next;
    if (!config.enabled || !rows.length) {
      clear();
      return;
    }
    const newest = rows.at(-1);
    if (available.at(-1)?.revision !== newest.revision) {
      arrival = performance.now() - Math.max(0, age) * 1000;
      // Allow a late translation of the current caption to be read, without
      // restarting the timer for an older row or a style/position change.
      if (shown.at(-1)?.seq === newest.seq) shownAt = arrival;
    }
    const incoming = new Map([...rows, ...updates].map(row => [row.seq, row]));
    shown = shown.map(row => incoming.get(row.seq) || row);
    available = rows;
    refresh();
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
