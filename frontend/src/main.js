import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import 'element-plus/dist/index.css'
import './style.css'
import App from './App.vue'

// 全局注册 Element Plus，并启用中文语言包
createApp(App).use(ElementPlus, { locale: zhCn }).mount('#app')

