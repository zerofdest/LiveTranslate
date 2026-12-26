import { availableMonitors, primaryMonitor, PhysicalPosition } from '@tauri-apps/api/window'
import { LogicalSize } from '@tauri-apps/api/dpi'
import { win } from './bridge.js'

// Saved geometry uses logical units. Treat each monitor's origin in
// physical pixels and convert offsets inside that monitor using its DPI.
const within = (point, m, logical) => {
  const scale = logical ? m.scaleFactor : 1
  const x = point.x - m.position.x, y = point.y - m.position.y
  return x >= 0 && y >= 0 && x < m.size.width / scale - 32 && y < m.size.height / scale - 24
}

export async function restore(x, y, width, height, anchor) {
  const monitors = await availableMonitors()
  const saved = Number.isInteger(x) && Number.isInteger(y) && monitors.find(m => within({x,y},m,true))
  const monitor = saved || await primaryMonitor() || monitors[0]
  if (!monitor) return
  const area = monitor.workArea || monitor
  const scale = monitor.scaleFactor
  const chromeW=anchor === 'settings' ? 18 : 0
  const chromeH=anchor === 'settings' ? 46 : 0
  width = Math.min(width, Math.floor(area.size.width / scale) - chromeW)
  height = Math.min(height, Math.floor(area.size.height / scale) - chromeH)
  let left = area.position.x + (area.size.width - (width + chromeW) * scale) / 2
  let top = area.position.y + (area.size.height - (height + chromeH) * scale) / 2
  if (saved) {
    left = saved.position.x + (x - saved.position.x) * scale
    top = saved.position.y + (y - saved.position.y) * scale
  } else if (anchor !== 'settings') {
    if (anchor === 'main') left = area.position.x + area.size.width - (width + 20) * scale
    top = area.position.y + area.size.height - (height + 60) * scale
  }
  left = Math.min(area.position.x + area.size.width - (width + chromeW) * scale, Math.max(area.position.x, left))
  top = Math.min(area.position.y + area.size.height - (height + chromeH) * scale, Math.max(area.position.y, top))
  await win.setPosition(new PhysicalPosition(Math.round(left),Math.round(top)))
  await resize(width,height)
  return {left:Math.round(left), top:Math.round(top), width, height, area, scale}
}

// Dynamic line wrapping must not cause a position write or move the bottom
// lines off screen. Keep the chosen center, including across DPI boundaries.
export async function fitCaption(anchor,height) {
  if (!anchor) return resize(innerWidth,height)
  const {left,top,area,scale}=anchor
  const h=Math.min(height,Math.floor(area.size.height/scale))
  const centered=top + (anchor.height-h)*scale/2
  const bottom=area.position.y+area.size.height-h*scale
  const y=Math.round(Math.max(area.position.y,Math.min(bottom,centered)))
  await win.setPosition(new PhysicalPosition(left,y))
  await resize(anchor.width,h)
}
export async function movedCaption() {
  const [p,monitors]=await Promise.all([win.outerPosition(),availableMonitors()])
  const m=monitors.find(mon=>within(p,mon,false))
  if(!m) return null
  const savedPosition = {
    x:Math.round(m.position.x + (p.x - m.position.x)/m.scaleFactor),
    y:Math.round(m.position.y + (p.y - m.position.y)/m.scaleFactor),
  }
  return {left:p.x,top:p.y,width:innerWidth,height:innerHeight,area:m.workArea||m,scale:m.scaleFactor,savedPosition}
}

export const resize = (w,h) => win.setSize(new LogicalSize(Math.round(w), Math.round(h)))

export async function observe(callback) {
  let timer
  function schedule() {
    clearTimeout(timer)
    timer = setTimeout(async () => {
      if (!await win.isVisible() || await win.isMinimized() || await win.isMaximized()) return
      const [p,size,scale,monitors] = await Promise.all([
        win.outerPosition(), win.innerSize(), win.scaleFactor(), availableMonitors()
      ])
      const m = monitors.find(mon => within(p,mon,false))
      if (!m) return
      const x = Math.round(m.position.x + (p.x - m.position.x)/scale)
      const y = Math.round(m.position.y + (p.y - m.position.y)/scale)
      await callback({x, y, width:Math.round(size.width/scale), height:Math.round(size.height/scale)})
    }, 450)
  }
  await win.onMoved(schedule)
  await win.onResized(schedule)
}
