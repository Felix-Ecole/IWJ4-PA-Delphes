import { createApp } from 'vue'
import { createPinia } from 'pinia'
import './assets/main.css'

import App from './App.vue'
import router from './router'
import { initGlitchtip, initUmami } from './utils/telemetry'

const app = createApp(App)

app.use(createPinia())
app.use(router)

initGlitchtip(app, router)
initUmami()

app.mount('#app')
