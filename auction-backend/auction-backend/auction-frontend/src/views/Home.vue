<template>
  <div class="home-page">
    <div class="hero-section">
      <div class="particles-container">
        <div
          v-for="i in 20"
          :key="`particle-${i}`"
          class="particle"
          :style="getParticleStyle()"
        ></div>
      </div>
      <div class="hero-content">
        <h1 class="hero-title">
          <span class="gradient-text">发现珍品，竞拍梦想</span>
        </h1>
        <p class="hero-subtitle">安全、可靠的二手商品拍卖平台</p>
        <div class="hero-actions">
          <router-link to="/items" class="btn btn-primary btn-lg hover-glow">
            浏览拍卖品
          </router-link>
          <router-link v-if="authStore.isAuthenticated" to="/create-item" class="btn btn-primary btn-lg hover-glow">
           <el-icon><Upload /></el-icon>
            上传拍卖品
          </router-link>
          <router-link v-if="!authStore.isAuthenticated" to="/register" class="btn btn-gold btn-lg hover-glow-gold">
            立即注册
          </router-link>
        </div>
      </div>
      <div class="hero-stats">
        <div class="stat-item">
          <div class="stat-value">{{ stats.totalItems }}</div>
          <div class="stat-label">拍卖品</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ stats.totalUsers }}</div>
          <div class="stat-label">用户</div>
        </div>
        <div class="stat-item">
          <div class="stat-value">{{ stats.totalBids }}</div>
          <div class="stat-label">出价</div>
        </div>
      </div>
      <div class="hero-actions">

      </div>
      <div class="live-indicator">
        <div class="live-dot"></div>
        <span class="live-text">{{ onlineUsers }} 人在线</span>
      </div>
    </div>

    <div class="container">
      <!-- 热门拍卖品 -->
      <section class="featured-section">
        <div class="section-header">
          <h2 class="section-title">
            <span class="fire-icon">🔥</span>
            热门拍卖品
          </h2>
          <router-link to="/items" class="view-all-link">查看全部 →</router-link>
        </div>

        <div v-if="loading" class="loading-container">
          <LoadingState type="skeleton" variant="card" :count="4" />
        </div>

        <div v-else-if="featuredItems.length > 0" class="items-grid">
          <ItemCard
            v-for="(item, index) in featuredItems"
            :key="`featured-${item.id || index}`"
            :item="item"
            class="item-card-wrapper stagger-enter-active"
            :style="{ animationDelay: `${index * 100}ms` }"
          />
        </div>

        <div v-else class="empty-container">
          <EmptyState
            type="no-items"
            title="拍卖场还空着呢"
            description="成为第一个发布拍卖品的人"
            :show-action="true"
            button-text="发布我的第一个拍卖品"
            @action="handleCreateItem"
          />
        </div>
      </section>

      <!-- 商品分类 -->
      <section class="categories-section">
        <div class="section-header">
          <h2 class="section-title">商品分类</h2>
        </div>
        <div class="categories-grid">
          <div
            v-for="(category, index) in categories"
            :key="`category-${category.id}`"
            class="category-card stagger-enter-active"
            :style="{ animationDelay: `${index * 100}ms` }"
            @click="goToCategory(category.id)"
          >
            <div class="category-gradient" :style="{ background: category.gradient }"></div>
            <div class="category-icon">
              <el-icon><component :is="category.icon" /></el-icon>
            </div>
            <div class="category-name">{{ category.name }}</div>
            <div class="category-count">{{ category.count }} 件商品</div>
            <div class="category-overlay">
              <span class="browse-text">浏览</span>
            </div>
          </div>
        </div>
      </section>

      <!-- 即将结束 -->
      <section class="ending-soon-section">
        <div class="section-header">
          <h2 class="section-title">
            <span class="timer-icon">⏰</span>
            即将结束
          </h2>
          <router-link to="/items?sort=ending" class="view-all-link">查看全部 →</router-link>
        </div>

        <div v-if="loadingEnding" class="loading-container">
          <LoadingState type="skeleton" variant="card" :count="4" />
        </div>

        <div v-else-if="endingSoonItems.length > 0" class="items-grid">
          <ItemCard
            v-for="(item, index) in endingSoonItems"
            :key="`ending-${item.id || index}`"
            :item="item"
            class="item-card-wrapper stagger-enter-active"
            :style="{ animationDelay: `${index * 100}ms` }"
          />
        </div>

        <div v-else class="empty-container">
          <EmptyState
            type="no-data"
            title="暂无即将结束的拍卖品"
            description="查看其他热门拍卖品吧"
            :show-action="true"
            button-text="浏览全部拍卖品"
            @action="router.push('/items')"
          />
        </div>
      </section>
    </div>

    <!-- 新拍卖品通知 -->
    <div v-if="showNotification" class="new-item-notification notification-slide">
      <div class="notification-content">
        <el-icon class="notification-icon"><Goods /></el-icon>
        <div class="notification-text">
          <div class="notification-title">新拍卖品上架</div>
          <div class="notification-item">{{ newItemTitle }}</div>
        </div>
        <el-icon class="close-icon" @click="hideNotification"><Close /></el-icon>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useItemStore } from '@/stores/item'
import ItemCard from '@/components/ItemCard.vue'
import EmptyState from '@/components/EmptyState.vue'
import LoadingState from '@/components/LoadingState.vue'
import { Goods, ShoppingCart, OfficeBuilding, Trophy, Close } from '@element-plus/icons-vue'

const router = useRouter()
const authStore = useAuthStore()
const itemStore = useItemStore()

const loading = ref(true)
const loadingEnding = ref(true)
const featuredItems = ref<any[]>([])
const endingSoonItems = ref<any[]>([])
const onlineUsers = ref(0)
const showNotification = ref(false)
const newItemTitle = ref('')

let notificationInterval: any = null
let onlineUsersInterval: any = null

const stats = ref({
  totalItems: 156,
  totalUsers: 89,
  totalBids: 423,
})

const categories = ref([
  {
    id: 'electronics',
    name: '电子产品',
    icon: Goods,
    count: 8,
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  },
  {
    id: 'clothing',
    name: '服装配饰',
    icon: ShoppingCart,
    count: 0,
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
  },
  {
    id: 'furniture',
    name: '家居用品',
    icon: OfficeBuilding,
    count: 0,
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
  },
  {
    id: 'collectibles',
    name: '收藏品',
    icon: Trophy,
    count: 0,
    gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)'
  },
])

// 示例商品数据 - 包含完整的必要字段
const sampleItems = [
  {
    id: '1',
    title: 'iPhone 15 Pro',
    description: '二手 iPhone 15 Pro，9成新，功能完好，256GB，电池健康度92%。包含原装充电器和数据线',
    current_price: 3800,
    starting_price: 3500,
    image_url: 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab',
    images: ['https://images.unsplash.com/photo-1592750475338-74b7b21085ab'],
    status: 'active',
    end_time: new Date(Date.now() + 86400000 * 2).toISOString(),
    view_count: 245,
    bid_count: 18,
    category: 'electronics',
    seller: {
      username: '张三',
      avatar_url: undefined
    }
  },
  {
    id: '2',
    title: '苹果 MacBook Pro 2023',
    description: 'M2芯片，16GB内存，512GB固态硬盘，箱说齐全',
    current_price: 7800,
    starting_price: 7500,
    image_url: 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8',
    images: ['https://images.unsplash.com/photo-1517336714731-489689fd1ca8'],
    status: 'active',
    end_time: new Date(Date.now() + 86400000 * 1).toISOString(),
    view_count: 189,
    bid_count: 12,
    category: 'electronics',
    seller: {
      username: '李四',
      avatar_url: '/api/placeholder/40/40'
    }
  },
  {
    id: '3',
    title: '索尼全画幅相机',
    description: '索尼 Alpha 7 III 全画幅微单相机，配备24-70mm镜头，专业摄影设备，适合摄影爱好者',
    current_price: 4500,
    starting_price: 4200,
    image_url: 'https://imgservice.suning.cn/uimg1/b2c/image/zp_nyY8Xk08MwAzRgc5ihA.jpg_800w_800h_4e',
    images: ['https://imgservice.suning.cn/uimg1/b2c/image/zp_nyY8Xk08MwAzRgc5ihA.jpg_800w_800h_4e'],
    status: 'active',
    end_time: new Date(Date.now() + 86400000 * 3).toISOString(),
    view_count: 156,
    bid_count: 8,
    category: 'electronics',
    seller: {
      username: '王五',
      avatar_url: '/api/placeholder/40/40'
    }
  },
  {
    id: '4',
    title: '游戏主机 PS5',
    description: '索尼 PlayStation 5 游戏主机，附带2个手柄，支持4K游戏，包含《战神5》游戏光盘',
    current_price: 3000,
    starting_price: 2800,
    image_url: 'https://images.unsplash.com/photo-1606144042614-b2417e99c4e3',
    images: ['https://images.unsplash.com/photo-1606144042614-b2417e99c4e3'],
    status: 'active',
    end_time: new Date(Date.now() + 86400000 * 0.5).toISOString(),
    view_count: 98,
    bid_count: 5,
    category: 'collectibles',
    seller: {
      username: '赵六',
      avatar_url: '/api/placeholder/40/40'
    }
  }
]

const getParticleStyle = () => {
  const size = Math.random() * 10 + 5
  const left = Math.random() * 100
  const delay = Math.random() * 15
  const duration = Math.random() * 10 + 10
  return {
    width: `${size}px`,
    height: `${size}px`,
    left: `${left}%`,
    animationDelay: `${delay}s`,
    animationDuration: `${duration}s`,
  }
}

const loadFeaturedItems = async () => {
  loading.value = true
  try {
    // 尝试从API获取数据
    const response = await itemStore.fetchItems({
      status: 'active',
      limit: 4,
      sort: 'hot'
    })

    if (response && response.items && response.items.length > 0) {
      featuredItems.value = response.items.map(item => ({
        ...item,
        image_url: item.image_url || item.images?.[0] || '/api/placeholder/400/300'
      }))
    } else {
      // 使用示例数据
      featuredItems.value = [...sampleItems]
    }
  } catch (error) {
    console.warn('加载热门商品失败，使用示例数据:', error)
    featuredItems.value = [...sampleItems]
  } finally {
    // 确保数据是响应式的
    await nextTick()
    loading.value = false
  }
}

const loadEndingSoonItems = async () => {
  loadingEnding.value = true
  try {
    const response = await itemStore.fetchItems({
      status: 'active',
      sort: 'ending',
      limit: 4
    })

    if (response && response.items && response.items.length > 0) {
      endingSoonItems.value = response.items.map(item => ({
        ...item,
        image_url: item.image_url || item.images?.[0] || '/api/placeholder/400/300'
      }))
    } else {
      // 使用示例数据，但按结束时间排序
      endingSoonItems.value = [...sampleItems]
        .sort((a, b) => new Date(a.end_time).getTime() - new Date(b.end_time).getTime())
        .slice(0, 4)
    }
  } catch (error) {
    console.warn('加载即将结束商品失败，使用示例数据:', error)
    endingSoonItems.value = [...sampleItems]
        .sort((a, b) => new Date(a.end_time).getTime() - new Date(b.end_time).getTime())
        .slice(0, 4)
  } finally {
    await nextTick()
    loadingEnding.value = false
  }
}

const loadStats = async () => {
  try {
    const response = await itemStore.fetchStats()
    if (response) {
      stats.value = response
    }
  } catch (error) {
    console.warn('加载统计数据失败:', error)
    // 保持默认值
  }
}

const goToCategory = (categoryId: string) => {
  router.push(`/items?category=${categoryId}`)
}

const handleCreateItem = () => {
  if (authStore.isAuthenticated) {
    router.push('/create-item')
  } else {
    router.push('/login')
  }
}

const showNewItemNotification = () => {
  const items = [
    '古董花瓶',
    '限量版手表',
    '复古相机',
    '艺术品',
    '珠宝首饰',
    '设计师包包',
    '稀有邮票',
    '纪念币'
  ]
  newItemTitle.value = items[Math.floor(Math.random() * items.length)]
  showNotification.value = true

  setTimeout(() => {
    hideNotification()
  }, 5000)
}

const hideNotification = () => {
  showNotification.value = false
}

const updateOnlineUsers = () => {
  // 模拟在线用户数变化
  const change = Math.floor(Math.random() * 5) - 2
  const newValue = onlineUsers.value + change
  onlineUsers.value = Math.max(10, Math.min(newValue, 100))
}

onMounted(async () => {
  try {
    // 并行加载数据
    await Promise.allSettled([
      loadFeaturedItems(),
      loadEndingSoonItems(),
      loadStats()
    ])

    // 初始化在线用户数
    onlineUsers.value = Math.floor(Math.random() * 40) + 20

    // 设置定时器
    notificationInterval = setInterval(() => {
      showNewItemNotification()
    }, 30000) // 30秒显示一次新商品通知

    onlineUsersInterval = setInterval(updateOnlineUsers, 10000) // 10秒更新一次在线用户数

    // 页面加载后显示一次通知
    setTimeout(() => {
      showNewItemNotification()
    }, 2000)
  } catch (error) {
    console.error('页面初始化失败:', error)
  }
})

onUnmounted(() => {
  // 清理定时器
  if (notificationInterval) {
    clearInterval(notificationInterval)
  }
  if (onlineUsersInterval) {
    clearInterval(onlineUsersInterval)
  }
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.home-page {
  min-height: 100vh;
  background: var(--color-bg-secondary);
}

.hero-section {
  background: var(--gradient-hero);
  background-size: 200% 200%;
  animation: gradientShift 15s ease infinite;
  color: var(--text-white);
  padding: var(--spacing-4xl) 0 var(--spacing-3xl);
  position: relative;
  overflow: hidden;
}

.particles-container {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow: hidden;
  pointer-events: none;
}

.particle {
  position: absolute;
  bottom: -20px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  animation: particleFloat linear infinite;
}

.hero-content {
  position: relative;
  text-align: center;
  max-width: 800px;
  margin: 0 auto var(--spacing-2xl);
  animation: slideInFromBottom 0.8s ease-out;
}

.hero-title {
  font-size: var(--font-size-5xl);
  font-weight: var(--font-weight-extrabold);
  margin-bottom: var(--spacing-md);
  line-height: 1.2;
}

.gradient-text {
  background: linear-gradient(135deg, #ffffff 0%, #ffd700 50%, #ffffff 100%);
  background-size: 200% 200%;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  animation: gradientShift 5s ease infinite;
}

.hero-subtitle {
  font-size: var(--font-size-xl);
  opacity: 0.95;
  margin-bottom: var(--spacing-xl);
  font-weight: var(--font-weight-normal);
}

.hero-actions {
  display: flex;
  gap: var(--spacing-md);
  justify-content: center;
  flex-wrap: wrap;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-md) var(--spacing-2xl);
  border-radius: var(--border-radius-full);
  font-weight: var(--font-weight-semibold);
  text-decoration: none;
  transition: all var(--transition-base);
  border: none;
  cursor: pointer;
  font-size: var(--font-size-base);
}

.btn-primary {
  background: var(--color-auction-orange);
  color: var(--text-white);
  box-shadow: 0 4px 15px rgba(237, 137, 54, 0.4);

  &:hover {
    background: var(--color-auction-orange-dark);
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(237, 137, 54, 0.6);
  }
}

.btn-gold {
  background: var(--gradient-gold);
  color: var(--text-white);
  box-shadow: 0 4px 15px rgba(212, 175, 55, 0.4);

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(212, 175, 55, 0.6);
  }
}

.hover-glow {
  transition: all 0.3s ease;

  &:hover {
    filter: brightness(1.1);
    box-shadow: 0 0 20px rgba(237, 137, 54, 0.6);
  }
}

.hover-glow-gold {
  transition: all 0.3s ease;

  &:hover {
    filter: brightness(1.1);
    box-shadow: 0 0 20px rgba(212, 175, 55, 0.6);
  }
}

.hero-stats {
  position: relative;
  display: flex;
  justify-content: center;
  gap: var(--spacing-3xl);
  max-width: 800px;
  margin: 0 auto;
  animation: slideInFromBottom 0.8s ease-out 0.2s backwards;
}

.stat-item {
  text-align: center;
  min-width: 100px;
}

.stat-value {
  font-size: var(--font-size-4xl);
  font-weight: var(--font-weight-bold);
  margin-bottom: var(--spacing-xs);
  background: linear-gradient(135deg, #ffffff 0%, #ffd700 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.stat-label {
  font-size: var(--font-size-base);
  opacity: 0.9;
  font-weight: var(--font-weight-medium);
}

.live-indicator {
  position: absolute;
  top: var(--spacing-lg);
  right: var(--spacing-lg);
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(10px);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--border-radius-full);
  animation: slideInFromTop 0.5s ease-out;
}

.live-dot {
  width: 8px;
  height: 8px;
  background: var(--color-success);
  border-radius: 50%;
  animation: pulse 1.5s ease-in-out infinite;
}

.live-text {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
}

.container {
  max-width: 1320px;
  margin: 0 auto;
  padding: var(--spacing-3xl) var(--spacing-lg);
}

section {
  margin-bottom: var(--spacing-4xl);

  &:last-of-type {
    margin-bottom: var(--spacing-2xl);
  }
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-2xl);
  flex-wrap: wrap;
  gap: var(--spacing-md);
}

.section-title {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-weight-bold);
  color: var(--color-text-primary);
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin: 0;
}

.fire-icon {
  animation: firePulse 0.5s ease-in-out infinite;
}

.timer-icon {
  animation: countdownPulse 1s ease-in-out infinite;
}

.view-all-link {
  color: var(--color-primary);
  text-decoration: none;
  font-weight: var(--font-weight-semibold);
  transition: all var(--transition-base);
  font-size: var(--font-size-base);
  white-space: nowrap;

  &:hover {
    color: var(--color-auction-orange);
    transform: translateX(4px);
  }
}

.loading-container {
  padding: var(--spacing-xl);
  display: flex;
  justify-content: center;
}

.empty-container {
  padding: var(--spacing-xl);
  display: flex;
  justify-content: center;
}

.items-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: var(--spacing-lg);
}

.item-card-wrapper {
  animation-fill-mode: both;
  height: 100%;
  display: flex;

  // 确保ItemCard组件正确填充
  & > * {
    width: 100%;
  }
}

.categories-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: var(--spacing-lg);
}

.category-card {
  background: var(--bg-primary);
  border-radius: var(--border-radius-xl);
  padding: var(--spacing-xl);
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-base);
  border: 2px solid transparent;
  position: relative;
  overflow: hidden;
  min-height: 180px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;

  &:hover {
    transform: translateY(-8px);
    box-shadow: var(--shadow-xl);
    border-color: var(--color-primary-light);

    .category-overlay {
      opacity: 1;
    }

    .category-icon {
      transform: scale(1.1) rotate(5deg);
    }
  }
}

.category-gradient {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  opacity: 0.05;
  transition: opacity var(--transition-base);
}

.category-card:hover .category-gradient {
  opacity: 0.15;
}

.category-icon {
  width: 72px;
  height: 72px;
  background: var(--color-bg-secondary);
  border-radius: var(--border-radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto var(--spacing-md);
  color: var(--color-primary);
  font-size: var(--font-size-3xl);
  transition: all var(--transition-base);
  position: relative;
  z-index: 1;
}

.category-name {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-xs);
  position: relative;
  z-index: 1;
}

.category-count {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  position: relative;
  z-index: 1;
}

.category-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(26, 54, 93, 0.9);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity var(--transition-base);
  z-index: 2;
}

.browse-text {
  color: var(--text-white);
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-lg);
  transform: translateY(20px);
  transition: transform var(--transition-base);
}

.category-card:hover .browse-text {
  transform: translateY(0);
}

.new-item-notification {
  position: fixed;
  top: var(--spacing-lg);
  right: var(--spacing-lg);
  z-index: var(--z-index-notification);
  max-width: 400px;
  animation: notification-slide 0.3s ease-out;
}

.notification-content {
  background: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  padding: var(--spacing-md);
  box-shadow: var(--shadow-2xl);
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  border-left: 4px solid var(--color-auction-orange);
}

.notification-icon {
  font-size: 24px;
  color: var(--color-auction-orange);
  flex-shrink: 0;
}

.notification-text {
  flex: 1;
  min-width: 0;
}

.notification-title {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-xs);
}

.notification-item {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.close-icon {
  cursor: pointer;
  color: var(--color-text-light);
  transition: color var(--transition-base);
  flex-shrink: 0;

  &:hover {
    color: var(--color-text-primary);
  }
}

// 动画关键帧
@keyframes gradientShift {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes particleFloat {
  0% {
    transform: translateY(0) rotate(0deg);
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    transform: translateY(-120vh) rotate(360deg);
    opacity: 0;
  }
}

@keyframes slideInFromBottom {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes slideInFromTop {
  from {
    opacity: 0;
    transform: translateY(-30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

@keyframes firePulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2); }
}

@keyframes countdownPulse {
  0%, 100% {
    transform: scale(1);
    color: inherit;
  }
  50% {
    transform: scale(1.1);
    color: var(--color-auction-orange);
  }
}

@keyframes notification-slide {
  from {
    transform: translateX(100%);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.stagger-enter-active {
  opacity: 0;
  transform: translateY(20px);
  animation: slideInFromBottom 0.5s ease forwards;
}

@include responsive(xs) {
  .hero-title {
    font-size: var(--font-size-3xl);
  }

  .hero-subtitle {
    font-size: var(--font-size-base);
  }

  .hero-actions {
    flex-direction: column;
    width: 100%;
  }

  .btn {
    width: 100%;
  }

  .hero-stats {
    gap: var(--spacing-lg);
    flex-wrap: wrap;
  }

  .stat-value {
    font-size: var(--font-size-2xl);
  }

  .live-indicator {
    position: relative;
    top: auto;
    right: auto;
    margin: var(--spacing-md) auto 0;
    justify-content: center;
  }

  .items-grid {
    grid-template-columns: 1fr;
  }

  .categories-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .section-title {
    font-size: var(--font-size-2xl);
  }

  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: var(--spacing-sm);
  }

  .view-all-link {
    align-self: flex-end;
  }

  .new-item-notification {
    left: var(--spacing-md);
    right: var(--spacing-md);
    max-width: none;
    top: var(--spacing-md);
  }
}

@include responsive(sm) {
  .items-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .categories-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .hero-actions {
    flex-direction: row;
    width: auto;
  }

  .btn {
    width: auto;
  }
}

@include responsive(md) {
  .items-grid {
    grid-template-columns: repeat(3, 1fr);
  }

  .categories-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

@include responsive(lg) {
  .items-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}

@include responsive(xl) {
  .items-grid {
    grid-template-columns: repeat(4, 1fr);
    gap: var(--spacing-xl);
  }
}
</style>