import { createRouter, createWebHistory } from 'vue-router'
import MainLayout from '../layouts/MainLayout.vue'

const routes = [
  {
    path: '/',
    component: MainLayout,
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('../views/HomeView.vue'),
        meta: { title: '工作台' },
      },
      {
        path: 'career',
        name: 'career',
        component: () => import('../views/CareerView.vue'),
        meta: { title: 'AI 职业规划' },
      },
      {
        path: 'skills',
        name: 'skills',
        component: () => import('../views/SkillsView.vue'),
        meta: { title: '能力画像' },
      },
      {
        path: 'resume',
        name: 'resume',
        component: () => import('../views/ResumeView.vue'),
        meta: { title: 'AI 智能简历' },
      },
      {
        path: 'interview',
        name: 'interview',
        component: () => import('../views/InterviewView.vue'),
        meta: { title: 'AI 模拟面试' },
      },
    ],
  },
  {
    path: '/admin',
    name: 'admin',
    component: () => import('../views/AdminView.vue'),
    meta: { title: '用户数据看板' },
  },
  { path: '/:pathMatch(.*)*', redirect: '/' },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

export default router
