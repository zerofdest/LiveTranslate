import { createApp } from 'vue'
import App from './App.vue'
import './theme.css'
import { notify } from './bridge.js'

window.addEventListener('unhandledrejection', event => notify(event.reason))
const app = createApp(App)
app.config.errorHandler = err => { console.error(err); notify(err) }
app.mount('#app')
