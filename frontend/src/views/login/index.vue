<template>
  <div class="sunny-book-login">
    <!-- ========== 动态背景层 ========== -->
    <div class="sky-layer">
      <div class="sun-core"></div>
      <div class="cloud cloud-a"></div>
      <div class="cloud cloud-b"></div>
      <div class="cloud cloud-c"></div>
    </div>

    <!-- 浮动的新闻卡片装饰（小） -->
    <div class="floating-cards">
      <div class="float-card fc-1">
        <div class="fc-line"></div><div class="fc-line short"></div>
      </div>
      <div class="float-card fc-2">
        <div class="fc-line"></div><div class="fc-line short"></div>
      </div>
      <div class="float-card fc-3">
        <div class="fc-line"></div><div class="fc-line short"></div>
      </div>
    </div>

    <!-- 环状波纹 -->
    <div class="ripple ripple-1"></div>
    <div class="ripple ripple-2"></div>

    <!-- 顶部横幅 -->
    <div class="top-banner">
      <div class="banner-content">
        <svg class="banner-icon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2">
          <circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>
        </svg>
        <span>NewsBloom · 清晨资讯管理平台</span>
        <span class="banner-date">{{ currentDate }}</span>
      </div>
    </div>

    <!-- 左侧装饰符号区 -->
    <div class="side-art left-art">
      <svg viewBox="0 0 120 300" width="70" height="160" fill="none">
        <circle cx="60" cy="30" r="4" fill="#fbbf24" opacity="0.5"/>
        <line x1="60" y1="38" x2="60" y2="80" stroke="#fcd34d" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.5"/>
        <rect x="40" y="90" width="40" height="30" rx="6" fill="none" stroke="#fcd34d" stroke-width="1.5" opacity="0.4"/>
        <line x1="45" y1="100" x2="55" y2="100" stroke="#fcd34d" stroke-width="1.5" opacity="0.4"/>
        <line x1="45" y1="107" x2="65" y2="107" stroke="#fcd34d" stroke-width="1.5" opacity="0.4"/>
        <circle cx="60" cy="160" r="3" fill="#fbbf24" opacity="0.4"/>
        <path d="M60 166v20" stroke="#fcd34d" stroke-width="1.5" stroke-dasharray="3 3" opacity="0.4"/>
        <rect x="42" y="190" width="36" height="28" rx="5" fill="none" stroke="#fcd34d" stroke-width="1.5" opacity="0.3"/>
        <line x1="47" y1="200" x2="57" y2="200" stroke="#fcd34d" stroke-width="1.5" opacity="0.3"/>
        <line x1="47" y1="207" x2="63" y2="207" stroke="#fcd34d" stroke-width="1.5" opacity="0.3"/>
        <circle cx="60" cy="250" r="4" fill="#fbbf24" opacity="0.5"/>
      </svg>
    </div>

    <!-- 右侧装饰符号区 -->
    <div class="side-art right-art">
      <svg viewBox="0 0 120 300" width="70" height="160" fill="none">
        <circle cx="60" cy="50" r="5" fill="#f59e0b" opacity="0.4"/>
        <line x1="60" y1="60" x2="60" y2="95" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="5 5" opacity="0.4"/>
        <circle cx="60" cy="120" r="8" fill="none" stroke="#fbbf24" stroke-width="1.5" opacity="0.3"/>
        <circle cx="47" cy="107" r="2.5" fill="#fcd34d" opacity="0.5"/>
        <circle cx="73" cy="113" r="3" fill="#fcd34d" opacity="0.5"/>
        <rect x="42" y="145" width="36" height="24" rx="6" fill="none" stroke="#f59e0b" stroke-width="1.5" opacity="0.35"/>
        <line x1="48" y1="153" x2="58" y2="153" stroke="#f59e0b" stroke-width="1.5" opacity="0.35"/>
        <line x1="48" y1="160" x2="62" y2="160" stroke="#f59e0b" stroke-width="1.5" opacity="0.35"/>
        <circle cx="60" cy="200" r="3" fill="#fbbf24" opacity="0.5"/>
        <path d="M60 206v18" stroke="#fcd34d" stroke-width="1.5" stroke-dasharray="4 4" opacity="0.4"/>
        <rect x="42" y="230" width="36" height="22" rx="5" fill="none" stroke="#fcd34d" stroke-width="1.5" opacity="0.3"/>
        <line x1="47" y1="238" x2="57" y2="238" stroke="#fcd34d" stroke-width="1.5" opacity="0.3"/>
        <line x1="47" y1="245" x2="63" y2="245" stroke="#fcd34d" stroke-width="1.5" opacity="0.3"/>
      </svg>
    </div>

    <!-- ========== 书本摊开布局：两张卡片 ========== -->
    <div class="book-spread">
      <!-- 左页：登录卡片 -->
      <div class="book-page left-page">
        <div class="login-card">
          <div class="brand-area">
            <div class="logo-icon">
              <svg viewBox="0 0 48 48" fill="none">
                <circle cx="24" cy="24" r="20" fill="url(#logoGrad)" opacity="0.3"/>
                <path d="M24 8v4M24 36v4M8 24h4M36 24h4M12.34 12.34l2.83 2.83M32.83 32.83l2.83 2.83M12.34 35.66l2.83-2.83M32.83 15.17l2.83-2.83" stroke="#F59E0B" stroke-width="2" stroke-linecap="round"/>
                <circle cx="24" cy="24" r="8" fill="#F59E0B" stroke="#FCD34D" stroke-width="2"/>
                <defs>
                  <radialGradient id="logoGrad" cx="0" cy="0" r="1" gradientTransform="translate(24 24) rotate(90) scale(20)">
                    <stop offset="0%" stop-color="#FCD34D"/>
                    <stop offset="100%" stop-color="#F59E0B" stop-opacity="0.1"/>
                  </radialGradient>
                </defs>
              </svg>
            </div>
            <h1 class="brand-title">NewsBloom</h1>
            <p class="brand-desc">清晨 · 新闻管理系统</p>
          </div>

          <el-form ref="formRef" :model="form" :rules="rules" label-position="top" class="login-form">
            <el-form-item label="用户名" prop="username">
              <el-input
                v-model="form.username"
                placeholder="请输入用户名"
                :prefix-icon="UserIcon"
                size="large"
                class="fresh-input"
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item label="密码" prop="password">
              <el-input
                v-model="form.password"
                type="password"
                placeholder="请输入密码"
                :prefix-icon="LockIcon"
                show-password
                size="large"
                class="fresh-input"
                @keyup.enter="handleLogin"
              />
            </el-form-item>

            <el-form-item label="验证码" prop="captchaCode">
              <div class="captcha-row">
                <el-input
                  v-model="form.captchaCode"
                  placeholder="验证码"
                  size="large"
                  class="fresh-input captcha-input"
                  @keyup.enter="handleLogin"
                />
                <div class="captcha-display" :class="{ shake: captchaShaking }" @click="refreshCaptcha">
                  <span class="captcha-code">{{ captchaText }}</span>
                </div>
              </div>
            </el-form-item>

            <el-form-item>
              <el-button
                type="primary"
                :loading="loading"
                size="large"
                class="login-btn"
                @click="handleLogin"
              >
                <template v-if="!loading">
                  <span>登 录</span>
                  <svg class="btn-arrow" viewBox="0 0 24 24" width="18" height="18">
                    <circle cx="12" cy="12" r="5" fill="currentColor"/>
                    <path d="M12 1v3M12 20v3M4.22 4.22l2.12 2.12M17.66 17.66l2.12 2.12M1 12h3M20 12h3M4.22 19.78l2.12-2.12M17.66 6.34l2.12-2.12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                  </svg>
                </template>
                <span v-else>验证中...</span>
              </el-button>
            </el-form-item>
          </el-form>

          <div class="footer-help">
            <div class="preset-title">快速体验账号</div>
            <div class="account-chips">
              <span class="chip" @click="quickFill('admin')">admin</span>
              <span class="chip" @click="quickFill('editor')">editor</span>
              <span class="chip" @click="quickFill('viewer')">viewer</span>
            </div>
            <p class="default-pwd">默认密码：admin123</p>
          </div>
        </div>
      </div>

      <!-- 右页：改造后的晨间快报卡片，内容丰富有层次 -->
      <div class="book-page right-page">
        <div class="morning-brief">
          <!-- 头部问候区 -->
          <div class="brief-header">
            <div class="header-icon">
              <svg viewBox="0 0 32 32" fill="none">
                <circle cx="16" cy="16" r="14" fill="#FEF3C7" stroke="#F59E0B" stroke-width="1.5"/>
                <path d="M16 6v2M16 24v2M6 16h2M24 16h2M9.5 9.5l1.5 1.5M21 21l1.5 1.5M9.5 22.5l1.5-1.5M21 11l1.5-1.5" stroke="#F59E0B" stroke-width="1.5" stroke-linecap="round"/>
                <circle cx="16" cy="16" r="4" fill="#FBBF24"/>
              </svg>
            </div>
            <div class="header-text">
              <h3 class="greeting">早安，编辑同行</h3>
              <p class="brief-time">{{ currentTime }}</p>
            </div>
          </div>

          <!-- 核心功能标签，增强品牌识别 -->
          <div class="feature-badges">
            <span class="badge">📰 精选新闻</span>
            <span class="badge">✏️ 实时编辑</span>
            <span class="badge">👥 多角色管理</span>
          </div>

          <!-- 今日新闻速览区域（层次感核心） -->
          <div class="news-digest">
            <div class="digest-title">
              <span class="title-dot"></span>
              <span class="title-text">· 今日晨间速览 ·</span>
              <span class="title-line"></span>
            </div>
            <div class="news-items">
              <div v-for="item in newsItems" :key="item.id" class="news-item">
                <div class="item-badge" :class="item.type">{{ item.category }}</div>
                <div class="item-content">
                  <div class="item-title">{{ item.title }}</div>
                  <div class="item-desc">{{ item.excerpt }}</div>
                </div>
              </div>
            </div>
          </div>

          <!-- 底部编辑推荐与动态 -->
          <div class="brief-footer">
            <div class="hot-topic">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L15 9H22L16 14L19 21L12 16.5L5 21L8 14L2 9H9L12 2Z" />
              </svg>
              <span>编辑推荐 · 数字新闻的未来</span>
            </div>
            <div class="update-note">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>
              </svg>
              <span>内容动态更新中</span>
            </div>
          </div>

          <!-- 页面装饰引语 -->
          <div class="brief-quote">
            <span class="quote-symbol">❝</span>
            <span class="quote-text">清晨的第一缕阳光里，藏着世界最新的故事。</span>
          </div>
        </div>
      </div>

      <!-- 书脊阴影 -->
      <div class="book-shadow"></div>
    </div>

    <!-- 底部动态名言 -->
    <div class="bottom-quote">
      <p class="quote-text">“早起的编辑有新闻读。” — 保持敏锐，记录时代。</p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, h } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getCaptcha } from '@/api/auth'
import { ElMessage } from 'element-plus'

const UserIcon = h('svg', {
  viewBox: '0 0 24 24', width: 18, height: 18, fill: 'none', stroke: 'currentColor',
  'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
  innerHTML: '<circle cx="12" cy="8" r="4"/><path d="M6 21v-2a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v2"/>'
})
const LockIcon = h('svg', {
  viewBox: '0 0 24 24', width: 18, height: 18, fill: 'none', stroke: 'currentColor',
  'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round',
  innerHTML: '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>'
})

const router = useRouter()
const userStore = useUserStore()

const formRef = ref(null)
const loading = ref(false)
const captchaText = ref('')
const captchaShaking = ref(false)

const form = reactive({
  username: '',
  password: '',
  captchaKey: '',
  captchaCode: ''
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  captchaCode: [{ required: true, message: '请输入验证码', trigger: 'blur' }]
}

const currentDate = computed(() => {
  const d = new Date()
  const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
  return `${d.getFullYear()}.${d.getMonth()+1}.${d.getDate()} ${weekdays[d.getDay()]}`
})

// 右侧当前时间（小时分钟）
const currentTime = ref('')
const updateCurrentTime = () => {
  const d = new Date()
  const hours = d.getHours().toString().padStart(2,'0')
  const minutes = d.getMinutes().toString().padStart(2,'0')
  currentTime.value = `${hours}:${minutes}`
}
// 新闻模拟数据
const newsItems = ref([
  {
    id: 1,
    category: '前沿',
    type: 'tech',
    title: 'AI 深度融入新闻采编全流程',
    excerpt: '智能写作与事实核查工具正在重塑清晨编辑部的工作流，效率提升40%。'
  },
  {
    id: 2,
    category: '文化',
    type: 'culture',
    title: '“城市记忆” 数字档案计划启动',
    excerpt: '多家媒体联合发起，以多媒体形式留存城市发展中的珍贵瞬间。'
  },
  {
    id: 3,
    category: '趋势',
    type: 'trend',
    title: 'NewsBloom 移动端即将上线',
    excerpt: '随时随地管理新闻选题，多端协同让资讯生产更轻盈。'
  }
])

onMounted(() => {
  refreshCaptcha()
  updateCurrentTime()
  // 可选：每分钟更新一次时间（增加生动性）
  setInterval(updateCurrentTime, 60000)
})

async function refreshCaptcha() {
  captchaShaking.value = true
  setTimeout(() => captchaShaking.value = false, 500)
  try {
    const res = await getCaptcha()
    if (res.code === 200 && res.data) {
      form.captchaKey = res.data.key
      captchaText.value = res.data.code
    }
  } catch {
    captchaText.value = Math.random().toString().substring(0, 4)
  }
}

function quickFill(role) {
  form.username = role
  form.password = 'admin123'
}

function getFirstAccessibleRoute() {
  const menuOrder = ['/dashboard', '/news', '/category', '/comment', '/user', '/role', '/audit']
  const permMap = {
    '/dashboard': 'system',
    '/news': 'news:page',
    '/category': 'category:page',
    '/comment': 'comment:page',
    '/user': 'user:page',
    '/role': 'role:page',
    '/audit': 'audit:page'
  }
  for (const path of menuOrder) {
    if (userStore.hasPermission(permMap[path])) return path
  }
  return ''
}

async function handleLogin() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loading.value = true
  try {
    await userStore.login({
      username: form.username,
      password: form.password,
      captchaKey: form.captchaKey,
      captchaCode: form.captchaCode
    })
    ElMessage.success('登录成功')
    const route = getFirstAccessibleRoute()
    router.push(route || '/')
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '登录失败')
    refreshCaptcha()
  } finally {
    loading.value = false
  }
}
</script>

<style lang="scss" scoped>
/* ===== 整体容器 ===== */
.sunny-book-login {
  position: relative;
  width: 100%;
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #e0f2fe 0%, #f0f9ff 20%, #fefce8 50%, #fdf4ff 80%, #fce7f3 100%);
  overflow: hidden;
  font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', sans-serif;
}

/* ===== 天空背景 ===== */
.sky-layer {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.sun-core {
  position: absolute;
  top: -70px;
  right: -50px;
  width: 260px;
  height: 260px;
  background: radial-gradient(circle, rgba(253, 224, 71, 0.55) 0%, rgba(252, 211, 77, 0.2) 45%, transparent 70%);
  border-radius: 50%;
  filter: blur(35px);
  animation: sunBeat 6s ease-in-out infinite;
}
@keyframes sunBeat {
  0%,100%{ transform: scale(1); opacity: 0.9; }
  50%{ transform: scale(1.05); opacity: 1; }
}
.cloud {
  position: absolute;
  background: rgba(255,255,255,0.7);
  border-radius: 50% / 60%;
  box-shadow: 0 10px 25px rgba(0,0,0,0.03);
  &::after {
    content: '';
    position: absolute;
    background: inherit;
    border-radius: 50%;
  }
}
.cloud-a {
  width: 160px; height: 60px; top: 18%; left: -10%;
  animation: driftCloud 25s linear infinite;
  &::after { width: 70px; height: 70px; top: -30px; left: 25px; }
}
.cloud-b {
  width: 130px; height: 50px; bottom: 20%; right: -8%;
  animation: driftCloud 30s linear infinite reverse;
  &::after { width: 60px; height: 60px; top: -25px; left: 15px; }
}
.cloud-c {
  width: 180px; height: 65px; top: 55%; left: 65%;
  animation: driftCloud 22s linear infinite 8s;
  &::after { width: 80px; height: 80px; top: -35px; left: 45px; }
}
@keyframes driftCloud {
  from { transform: translateX(0); }
  to { transform: translateX(120vw); }
}

/* ===== 浮动的新闻卡片装饰（小） ===== */
.floating-cards {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.float-card {
  position: absolute;
  width: 60px;
  height: 80px;
  background: rgba(255,255,255,0.35);
  backdrop-filter: blur(8px);
  border-radius: 10px;
  border: 1px solid rgba(255,255,255,0.5);
  box-shadow: 0 8px 18px rgba(0,0,0,0.04);
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 12px 10px;
  animation: floatCard 10s ease-in-out infinite;
}
.fc-line {
  height: 5px;
  border-radius: 3px;
  background: #fcd34d;
  opacity: 0.5;
  &.short { width: 60%; }
}
.fc-1 { top: 15%; left: 12%; animation-delay: 0s; }
.fc-2 { top: 70%; right: 8%; animation-delay: -3s; }
.fc-3 { bottom: 12%; left: 20%; animation-delay: -7s; }
@keyframes floatCard {
  0%,100%{ transform: translateY(0) rotate(0deg); }
  50%{ transform: translateY(-25px) rotate(2deg); }
}

/* 波纹 */
.ripple {
  position: absolute;
  border-radius: 50%;
  border: 1px solid rgba(251,191,36,0.2);
  pointer-events: none;
  animation: expandRipple 8s linear infinite;
}
.ripple-1 {
  width: 300px; height: 300px;
  top: 25%; left: 15%;
  animation-delay: 0s;
}
.ripple-2 {
  width: 400px; height: 400px;
  bottom: 10%; right: 10%;
  animation-delay: -4s;
}
@keyframes expandRipple {
  0%{ transform: scale(0.8); opacity: 0.6; }
  100%{ transform: scale(1.8); opacity: 0; }
}

/* ===== 顶部横幅 ===== */
.top-banner {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 20;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(255,255,255,0.8);
  padding: 10px 28px;
  display: flex;
  justify-content: center;
}
.banner-content {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: #475569;
  font-weight: 500;
}
.banner-icon {
  color: #f59e0b;
  margin-right: 2px;
}
.banner-date {
  margin-left: 12px;
  font-size: 12px;
  color: #64748b;
  font-weight: 400;
}

/* ===== 侧边装饰 ===== */
.side-art {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  z-index: 5;
  pointer-events: none;
  opacity: 0.7;
}
.left-art {
  left: 6%;
}
.right-art {
  right: 6%;
}

/* ========== 书本布局核心 ========== */
.book-spread {
  position: relative;
  z-index: 10;
  display: flex;
  justify-content: center;
  align-items: stretch;
  filter: drop-shadow(0 20px 30px rgba(0,0,0,0.08));
}

.book-page {
  position: relative;
  width: 420px;
  min-height: 580px;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  backdrop-filter: blur(20px);
  border-radius: 24px;
  transition: transform 0.4s ease;
  box-shadow: 0 20px 35px -12px rgba(0,0,0,0.15);

  &::-webkit-scrollbar {
    width: 4px;
  }
  &::-webkit-scrollbar-track {
    background: rgba(0,0,0,0.05);
    border-radius: 4px;
  }
  &::-webkit-scrollbar-thumb {
    background: #fbbf24;
    border-radius: 4px;
  }
}

/* 左页：暖白背景带细微纹理 */
.left-page {
  transform: perspective(1200px) rotateY(2deg);
  margin-right: -8px;
  background: rgba(255, 253, 245, 0.96);
  border: 1px solid rgba(255,245,215,0.9);
  border-top-right-radius: 6px;
  border-bottom-right-radius: 6px;
  box-shadow: 0 25px 40px -12px rgba(0,0,0,0.2), inset 0 1px 0 rgba(255,255,240,0.8);
}

/* 右页：暖橙色渐变基底 */
.right-page {
  transform: perspective(1200px) rotateY(-2deg);
  margin-left: -8px;
  background: linear-gradient(135deg, rgba(255,250,225,0.92) 0%, rgba(255,245,205,0.96) 100%);
  border: 1px solid rgba(253, 186, 116, 0.5);
  border-top-left-radius: 6px;
  border-bottom-left-radius: 6px;
  box-shadow: 0 25px 40px -12px rgba(0,0,0,0.2), inset 0 1px 2px rgba(255,245,200,0.8);
}

/* 书脊阴影 */
.book-shadow {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 16px;
  transform: translateX(-50%);
  background: linear-gradient(
    to right,
    transparent 0%,
    rgba(0,0,0,0.06) 20%,
    rgba(0,0,0,0.12) 50%,
    rgba(0,0,0,0.06) 80%,
    transparent 100%
  );
  pointer-events: none;
  z-index: 5;
  border-radius: 2px;
}

/* ===== 登录卡片内部 ===== */
.login-card {
  padding: 24px 30px 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.brand-area {
  text-align: center;
  margin-bottom: 20px;
}
.logo-icon {
  width: 52px; height: 52px;
  margin: 0 auto 10px;
  color: #f59e0b;
  filter: drop-shadow(0 4px 8px rgba(245,158,11,0.2));
}
.brand-title {
  margin: 0;
  font-size: 28px;
  font-weight: 700;
  color: #0f172a;
  letter-spacing: -0.5px;
  background: linear-gradient(135deg, #d97706, #f59e0b);
  background-clip: text;
  -webkit-background-clip: text;
  color: transparent;
}
.brand-desc {
  margin: 6px 0 0;
  font-size: 12px;
  color: #64748b;
}

.login-form {
  :deep(.el-form-item) { margin-bottom: 18px; }
  :deep(.el-form-item__label) {
    color: #1e293b; font-size: 13px; font-weight: 600;
  }
  :deep(.fresh-input .el-input__wrapper) {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02);
    transition: all 0.2s;
    &:hover { border-color: #fbbf24; background: #fffdf5; }
    &.is-focus {
      border-color: #f59e0b;
      box-shadow: 0 0 0 3px rgba(245,158,11,0.12);
    }
  }
  :deep(.fresh-input .el-input__inner) { color: #0f172a; }
  :deep(.fresh-input .el-input__prefix) { color: #94a3b8; }
  :deep(.fresh-input .el-input__wrapper.is-focus .el-input__prefix) { color: #f59e0b; }
}

.captcha-row { display: flex; gap: 10px; align-items: stretch; }
.captcha-input { flex: 1; }
.captcha-display {
  width: 110px; min-height: 42px;
  background: #fff7ed;
  border: 1px solid #fed7aa;
  border-radius: 14px;
  display: flex; align-items: center; justify-content: center;
  cursor: pointer; user-select: none;
  transition: 0.3s;
  flex-shrink: 0;
  &:hover { background: #fff0da; border-color: #fbbf24; }
  &.shake { animation: shakeIt 0.4s ease; }
}
.captcha-code {
  font-size: 20px; font-weight: 700; color: #d97706;
  letter-spacing: 6px; font-family: 'Courier New', monospace;
  text-shadow: 1px 1px 0 rgba(0,0,0,0.05);
  user-select: none;
}
@keyframes shakeIt {
  0%,100%{ transform: translateX(0); }
  20%{ transform: translateX(-4px); }
  40%{ transform: translateX(4px); }
  60%{ transform: translateX(-3px); }
  80%{ transform: translateX(3px); }
}

.login-btn {
  width: 100%; height: 46px; border-radius: 14px;
  font-size: 15px; font-weight: 600; letter-spacing: 2px;
  border: none;
  background: linear-gradient(105deg, #fbbf24 0%, #f59e0b 50%, #ea580c 100%);
  background-size: 200% 200%;
  animation: btnGrad 3s ease infinite;
  color: white;
  box-shadow: 0 8px 20px rgba(245,158,11,0.35);
  transition: all 0.2s;
  &:hover { box-shadow: 0 12px 28px rgba(245,158,11,0.5); transform: translateY(-2px); }
}
.btn-arrow { transition: transform 0.3s; margin-left: 6px;}
.login-btn:hover .btn-arrow { transform: rotate(90deg); }
@keyframes btnGrad {
  0%,100%{ background-position: 0% 50%; }
  50%{ background-position: 100% 50%; }
}

.footer-help { margin-top: 18px; text-align: center; }
.preset-title { font-size: 11px; color: #64748b; margin-bottom: 8px; }
.account-chips { display: flex; justify-content: center; gap: 8px; margin-bottom: 8px; }
.chip {
  padding: 5px 14px; border-radius: 30px;
  font-size: 11px; font-weight: 500;
  background: #f8fafc; border: 1px solid #e2e8f0;
  color: #475569; cursor: pointer; transition: all 0.2s;
  &:hover { background: #fef3c7; border-color: #fbbf24; color: #b45309; transform: translateY(-1px); }
}
.default-pwd { margin: 0; font-size: 10px; color: #94a3b8; }

/* ===== 右侧：晨间快报完整重构 ===== */
.morning-brief {
  padding: 28px 24px 26px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  height: 100%;
}

.brief-header {
  display: flex;
  align-items: center;
  gap: 12px;
  border-bottom: 1px dashed rgba(245,158,11,0.3);
  padding-bottom: 12px;
}
.header-icon svg {
  width: 44px;
  height: 44px;
}
.header-text {
  flex: 1;
}
.greeting {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: #3b2e1e;
  letter-spacing: -0.2px;
}
.brief-time {
  font-size: 12px;
  color: #b45309;
  margin: 2px 0 0;
  font-weight: 500;
}

.feature-badges {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  .badge {
    background: rgba(255,237,213,0.8);
    backdrop-filter: blur(2px);
    padding: 4px 12px;
    border-radius: 40px;
    font-size: 11px;
    font-weight: 500;
    color: #b45309;
    border: 1px solid #fed7aa;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02);
  }
}

.news-digest {
  background: rgba(255,248,225,0.6);
  border-radius: 20px;
  padding: 14px 16px;
  border: 1px solid rgba(253,186,116,0.4);
  backdrop-filter: blur(4px);
  box-shadow: 0 6px 12px -8px rgba(0,0,0,0.05);
}
.digest-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 14px;
  .title-dot {
    width: 6px;
    height: 6px;
    background: #f59e0b;
    border-radius: 50%;
  }
  .title-text {
    font-size: 12px;
    font-weight: 600;
    color: #7c2d12;
    letter-spacing: 1px;
  }
  .title-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, #fed7aa, transparent);
  }
}
.news-items {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.news-item {
  display: flex;
  gap: 12px;
  .item-badge {
    width: 48px;
    height: 26px;
    background: #fff1e6;
    border-radius: 40px;
    font-size: 10px;
    font-weight: 600;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #b45309;
    flex-shrink: 0;
    border: 1px solid #ffe1b9;
    &.tech { background: #eef2ff; color: #1e40af; border-color: #bfdbfe; }
    &.culture { background: #f3e8ff; color: #6b21a5; border-color: #e9d5ff; }
    &.trend { background: #e0f2fe; color: #0e7490; border-color: #bae6fd; }
  }
  .item-content {
    flex: 1;
  }
  .item-title {
    font-size: 14px;
    font-weight: 600;
    color: #2d3a3a;
    margin-bottom: 4px;
  }
  .item-desc {
    font-size: 11px;
    color: #5b6e6e;
    line-height: 1.4;
  }
}

.brief-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 4px;
  font-size: 11px;
  padding: 8px 6px 0;
  border-top: 1px dashed rgba(188, 132, 48, 0.3);
  .hot-topic, .update-note {
    display: flex;
    align-items: center;
    gap: 6px;
    color: #b45309;
    background: rgba(255,237,213,0.6);
    padding: 4px 10px;
    border-radius: 30px;
    backdrop-filter: blur(2px);
  }
  svg {
    stroke: #d97706;
  }
}

.brief-quote {
  margin-top: 8px;
  text-align: center;
  font-size: 11px;
  font-style: italic;
  color: #926c3e;
  background: rgba(255,241,214,0.7);
  padding: 10px 8px;
  border-radius: 20px;
  .quote-symbol {
    font-size: 16px;
    font-weight: 600;
    margin-right: 5px;
    color: #f59e0b;
  }
  .quote-text {
    opacity: 0.9;
  }
}

/* ===== 底部名言 ===== */
.bottom-quote {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 15;
  background: rgba(255,250,225,0.7);
  backdrop-filter: blur(12px);
  border-radius: 40px;
  padding: 8px 28px;
  border: 1px solid rgba(253,186,116,0.5);
  box-shadow: 0 4px 12px rgba(0,0,0,0.04);
}
.quote-text {
  margin: 0;
  font-size: 12px;
  color: #5b4b2e;
  font-style: italic;
}

/* 响应式：小屏幕时隐藏右页，恢复单卡片 */
@media (max-width: 880px) {
  .right-page {
    display: none;
  }
  .left-page {
    transform: none;
    margin-right: 0;
    border-radius: 28px;
  }
  .book-shadow {
    display: none;
  }
  .side-art {
    opacity: 0.25;
  }
}
</style>