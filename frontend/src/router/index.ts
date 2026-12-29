import { createRouter, createWebHistory } from 'vue-router'

import HomeView from '@/views/HomeView.vue'
import PlaceholderView from '@/views/PlaceholderView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    {
      path: '/projects',
      name: 'projects',
      component: PlaceholderView,
      meta: { title: '项目与环境', milestone: 'M2', desc: '项目/环境的创建、查看与切换（base_url、变量、账号引用）' },
    },
    {
      path: '/recordings',
      name: 'recordings',
      component: PlaceholderView,
      meta: { title: '录制会话', milestone: 'M3', desc: '开始/停止 mitmdump 录制，查看 capture 列表与脱敏结果' },
    },
    {
      path: '/cases',
      name: 'cases',
      component: PlaceholderView,
      meta: { title: '用例管理', milestone: 'M4', desc: '流量转 YAML 用例，列表、详情、启停与编辑保存' },
    },
    {
      path: '/runs',
      name: 'runs',
      component: PlaceholderView,
      meta: { title: '运行记录', milestone: 'M5–M6', desc: '回放任务、Worker 状态、JSON Diff 与运行详情报告' },
    },
  ],
})

export default router
