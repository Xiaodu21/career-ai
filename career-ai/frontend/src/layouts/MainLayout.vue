<template>
  <el-container class="app-shell">
    <el-aside :width="isMobile ? '0px' : '232px'" class="sidebar">
      <div class="brand">
        <div class="brand-logo">航</div>
        <div>
          <div class="brand-name">职航 AI</div>
          <div class="brand-sub">大学生智能职业发展平台</div>
        </div>
      </div>

      <el-menu
        :default-active="route.path"
        :mode="isMobile ? 'horizontal' : 'vertical'"
        router
        class="side-menu"
        :collapse="false"
      >
        <el-menu-item index="/">
          <el-icon><HomeFilled /></el-icon>
          <span>工作台</span>
        </el-menu-item>
        <el-menu-item index="/career">
          <el-icon><Compass /></el-icon>
          <span>AI 职业规划</span>
        </el-menu-item>
        <el-menu-item index="/skills">
          <el-icon><DataAnalysis /></el-icon>
          <span>能力画像</span>
        </el-menu-item>
        <el-menu-item index="/resume">
          <el-icon><Document /></el-icon>
          <span>AI 智能简历</span>
        </el-menu-item>
        <el-menu-item index="/interview">
          <el-icon><ChatDotRound /></el-icon>
          <span>AI 模拟面试</span>
        </el-menu-item>
      </el-menu>

      <div class="sidebar-foot">
        <span class="dot"></span>
        MVP 演示版 · 无需配置密钥
      </div>
    </el-aside>

    <el-container class="content-shell">
      <el-header class="topbar">
        <div class="topbar-left">
          <el-select
            v-if="isMobile"
            :model-value="route.path"
            size="small"
            class="mobile-nav"
            @change="onNavChange"
          >
            <el-option label="工作台" value="/" />
            <el-option label="AI 职业规划" value="/career" />
            <el-option label="能力画像" value="/skills" />
            <el-option label="AI 智能简历" value="/resume" />
            <el-option label="AI 模拟面试" value="/interview" />
          </el-select>
          <template v-else>
            <span class="crumb">职航 AI</span>
            <el-icon class="crumb-sep"><ArrowRight /></el-icon>
            <strong>{{ route.meta.title || '工作台' }}</strong>
          </template>
        </div>
        <div class="topbar-right">
          <template v-if="user">
            <span class="user-phone">{{ user.phone }}</span>
            <el-button size="small" text @click="signOut">退出</el-button>
          </template>
          <el-tag v-else type="success" size="small" effect="plain" round>系统运行中</el-tag>
        </div>
      </el-header>

      <el-main class="main-area">
        <div class="page-wrap">
          <div v-if="!user" class="web-auth-panel">
            <div class="auth-heading">{{ authMode === 'login' ? '手机号登录' : '手机号注册' }}</div>
            <p>测试版支持手机号和密码登录，无需企业认证。简历和面试记录仅自己可见。</p>
            <el-input v-model="phone" maxlength="11" placeholder="请输入 11 位手机号" />
            <el-input v-model="password" type="password" show-password placeholder="请输入密码（注册至少 6 位）" @keyup.enter="submitAuth" />
            <el-button type="primary" :loading="authLoading" @click="submitAuth">{{ authMode === 'login' ? '登录' : '注册并登录' }}</el-button>
            <el-button text @click="toggleAuthMode">{{ authMode === 'login' ? '还没有账号？点击注册' : '已有账号？点击登录' }}</el-button>
            <el-button text type="info" @click="$router.push('/admin')">管理员数据看板</el-button>
            <div v-if="authError" class="auth-error">{{ authError }}</div>
          </div>
          <router-view v-else />
        </div>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../api'
import { authenticate, clearSession, getUser } from '../auth'

const route = useRoute()
const router = useRouter()
const isMobile = ref(false)
const user = ref(getUser())
const phone = ref('')
const password = ref('')
const authMode = ref('login')
const authLoading = ref(false)
const authError = ref('')

function toggleAuthMode() {
  authMode.value = authMode.value === 'login' ? 'register' : 'login'
  authError.value = ''
}

async function submitAuth() {
  authError.value = ''
  if (!/^1\d{10}$/.test(phone.value)) { authError.value = '请输入正确的 11 位手机号'; return }
  if (password.value.length < 6) { authError.value = '密码至少需要 6 位'; return }
  authLoading.value = true
  try {
    const data = await authenticate(authMode.value, phone.value, password.value)
    user.value = data.user
    password.value = ''
  } catch (error) {
    authError.value = error.response?.data?.detail || '登录失败，请稍后重试'
  } finally {
    authLoading.value = false
  }
}

function signOut() {
  clearSession()
  user.value = null
  router.push('/')
}

function onNavChange(path) {
  router.push(path)
}

const checkScreen = () => {
  isMobile.value = window.innerWidth <= 900
}

async function validateSession() {
  if (!user.value) return
  try {
    const response = await api.get('/auth/me')
    user.value = response.data
  } catch (error) {
    if (error.response?.status === 401) {
      clearSession()
      user.value = null
    }
  }
}

function handleAuthExpired() {
  user.value = null
  router.push('/')
}

onMounted(() => {
  checkScreen()
  validateSession()
  window.addEventListener('resize', checkScreen)
  window.addEventListener('career-ai-auth-expired', handleAuthExpired)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', checkScreen)
  window.removeEventListener('career-ai-auth-expired', handleAuthExpired)
})
</script>

<style scoped>
.web-auth-panel {
  max-width: 460px;
  margin: 40px auto;
  padding: 28px;
  background: #fff;
  border: 1px solid #e8ebf2;
  border-radius: 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.web-auth-panel p { margin: 0 0 6px; color: #6b7280; line-height: 1.7; }
.auth-heading { font-size: 22px; font-weight: 700; }
.auth-error { color: #dc2626; font-size: 13px; }
.user-phone { margin-right: 12px; color: #4b5563; }
.app-shell {
  height: 100vh;
  min-height: 620px;
}

.sidebar {
  background: linear-gradient(180deg, #1e1b4b 0%, #17153a 100%);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  transition: width 0.2s ease;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 24px 20px 20px;
  color: #fff;
}

.brand-logo {
  width: 40px;
  height: 40px;
  flex: 0 0 40px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, #818cf8, #22d3ee);
  box-shadow: 0 6px 16px rgba(99, 102, 241, 0.4);
}

.brand-name {
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.brand-sub {
  font-size: 11px;
  color: #a5b4fc;
  margin-top: 2px;
  white-space: nowrap;
}

.side-menu {
  flex: 1;
  border: none;
  background: transparent;
  padding: 4px 10px;
}

.side-menu :deep(.el-menu-item) {
  color: #c7d2fe;
  border-radius: 10px;
  margin-bottom: 6px;
  height: 46px;
}

.side-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, rgba(99, 102, 241, 0.35), rgba(34, 211, 238, 0.12));
  color: #fff;
}

.side-menu :deep(.el-menu-item:hover) {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.sidebar-foot {
  padding: 16px 20px 22px;
  font-size: 12px;
  color: #a5b4fc;
  display: flex;
  align-items: center;
  gap: 8px;
  white-space: nowrap;
}

.dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #34d399;
  box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.18);
}

.content-shell {
  min-width: 0;
}

.topbar {
  height: 64px;
  background: #fff;
  border-bottom: 1px solid #eef0f5;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
}

.topbar-left {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
}

.topbar-left strong {
  font-size: 15px;
}

.mobile-nav {
  width: 150px;
}

.crumb {
  color: #9ca3af;
}

.crumb-sep {
  color: #d1d5db;
  font-size: 12px;
}

.main-area {
  padding: 28px;
  overflow-y: auto;
}

@media (max-width: 900px) {
  .sidebar {
    width: 0 !important;
  }
  .topbar {
    padding: 0 16px;
  }
  .main-area {
    padding: 16px;
  }
  .side-menu {
    display: none;
  }
}
</style>
