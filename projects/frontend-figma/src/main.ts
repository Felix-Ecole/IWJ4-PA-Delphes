import { createApp } from 'vue';
import { createPinia } from 'pinia';
import { createHead } from '@unhead/vue/client';
import App from './App.vue';
import { router } from './router';
import { registerDirectives } from './directives';
import { initGlitchtip, initUmami } from './utils/telemetry';
import './assets/styles/main.css';

const app = createApp(App);
const pinia = createPinia();
const head = createHead();

app.use(pinia);
app.use(router);
app.use(head);

registerDirectives(app);
initGlitchtip(app, router);
initUmami();

app.mount('#app');
