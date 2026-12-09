<template>
  <div class="profile-page">
    <div class="page-header">
      <div class="page-header-inner">
        <h1 class="page-title">个人中心</h1>
        <p class="page-subtitle">管理您的账户信息和设置</p>
      </div>
    </div>

    <div class="container">
      <div class="profile-layout">
        <aside class="profile-sidebar">
          <div class="user-card">
            <div class="user-avatar-large">
              <img v-if="user?.avatar_url" :src="user.avatar_url" alt="avatar" />
              <el-icon v-else><User /></el-icon>
            </div>
            <h3 class="user-name">{{ user?.username }}</h3>
            <p class="user-email">{{ user?.email }}</p>
            <div class="user-stats">
              <div class="stat-item">
                <div class="stat-value">{{ userStats.items_count || 0 }}</div>
                <div class="stat-label">拍卖品</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ userStats.bids_count || 0 }}</div>
                <div class="stat-label">出价</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">{{ userStats.wins_count || 0 }}</div>
                <div class="stat-label">获胜</div>
              </div>
            </div>
          </div>

          <nav class="profile-nav">
            <div
              v-for="tab in tabs"
              :key="tab.id"
              class="nav-item"
              :class="{ active: activeTab === tab.id }"
              @click="activeTab = tab.id"
            >
              <el-icon><component :is="tab.icon" /></el-icon>
              <span>{{ tab.label }}</span>
            </div>
          </nav>
        </aside>

        <main class="profile-content">
          <div v-if="activeTab === 'info'" class="tab-content">
            <div class="card">
              <div class="card-header">
                <h3>基本信息</h3>
              </div>
              <el-form
                ref="profileFormRef"
                :model="profileForm"
                :rules="profileRules"
                label-width="100px"
                class="profile-form"
              >
                <el-form-item label="用户名" prop="username">
                  <el-input v-model="profileForm.username" disabled />
                </el-form-item>
                <el-form-item label="邮箱" prop="email">
                  <el-input v-model="profileForm.email" disabled />
                </el-form-item>
                <el-form-item label="头像">
                  <div class="avatar-upload">
                    <div class="avatar-preview">
                      <img v-if="profileForm.avatar_url" :src="profileForm.avatar_url" alt="avatar" />
                      <el-icon v-else><User /></el-icon>
                    </div>
                    <el-upload
                      :action="uploadUrl"
                      :headers="uploadHeaders"
                      :show-file-list="false"
                      :on-success="handleAvatarSuccess"
                      :before-upload="beforeAvatarUpload"
                      accept="image/*"
                    >
                      <el-button type="primary">更换头像</el-button>
                    </el-upload>
                  </div>
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="saving" @click="saveProfile">保存</el-button>
                </el-form-item>
              </el-form>
            </div>

            <div class="card">
              <div class="card-header">
                <h3>修改密码</h3>
              </div>
              <el-form
                ref="passwordFormRef"
                :model="passwordForm"
                :rules="passwordRules"
                label-width="100px"
                class="password-form"
              >
                <el-form-item label="当前密码" prop="current_password">
                  <el-input v-model="passwordForm.current_password" type="password" show-password />
                </el-form-item>
                <el-form-item label="新密码" prop="new_password">
                  <el-input v-model="passwordForm.new_password" type="password" show-password />
                </el-form-item>
                <el-form-item label="确认密码" prop="confirm_password">
                  <el-input v-model="passwordForm.confirm_password" type="password" show-password />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="changingPassword" @click="changePassword">
                    修改密码
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </div>

          <div v-if="activeTab === 'items'" class="tab-content">
            <div class="card">
              <div class="card-header">
                <h3>我的拍卖品</h3>
              </div>
              <div v-if="loading" class="loading-container">
                <el-skeleton :rows="3" animated />
              </div>
              <div v-else-if="myItems.length > 0" class="items-list">
                <div
                  v-for="item in myItems"
                  :key="item.id"
                  class="item-row"
                  @click="goToItem(item.id)"
                >
                  <div class="item-image">
                    <el-image :src="item.images[0]" fit="cover" />
                  </div>
                  <div class="item-info">
                    <div class="item-title">{{ item.title }}</div>
                    <div class="item-meta">
                      <span class="status-badge" :class="`status-${item.status}`">
                        {{ getStatusText(item.status) }}
                      </span>
                      <span class="bid-count">{{ item.bid_count }} 次出价</span>
                    </div>
                  </div>
                  <div class="item-price price">¥{{ formatPrice(item.current_price) }}</div>
                </div>
              </div>
              <div v-else class="empty-state">
                <el-icon><Box /></el-icon>
                <p>暂无拍卖品</p>
                <el-button type="primary" @click="router.push('/items/create')">发布拍卖品</el-button>
              </div>
            </div>
          </div>

          <div v-if="activeTab === 'bids'" class="tab-content">
            <div class="card">
              <div class="card-header">
                <h3>我的出价</h3>
              </div>
              <div v-if="loading" class="loading-container">
                <el-skeleton :rows="3" animated />
              </div>
              <div v-else-if="myBids.length > 0" class="bids-list">
                <div
                  v-for="bid in myBids"
                  :key="bid.id"
                  class="bid-row"
                  @click="goToItem(bid.item_id)"
                >
                  <div class="bid-item">
                    <div class="item-title">{{ bid.item?.title }}</div>
                    <div class="bid-time">{{ formatTime(bid.created_at) }}</div>
                  </div>
                  <div class="bid-amount price">¥{{ formatPrice(bid.amount) }}</div>
                  <div class="bid-status">
                    <el-tag v-if="bid.is_top_bid" type="success">领先</el-tag>
                    <el-tag v-else type="info">落后</el-tag>
                  </div>
                </div>
              </div>
              <div v-else class="empty-state">
                <el-icon><ChatDotRound /></el-icon>
                <p>暂无出价记录</p>
                <el-button type="primary" @click="router.push('/items')">浏览拍卖品</el-button>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage, type FormInstance, type FormRules, type UploadProps } from 'element-plus'
import { useAuthStore } from '@/stores/auth'
import { useItemStore } from '@/stores/item'
import { User, Box, ChatDotRound, Goods, ChatLineSquare } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'

dayjs.extend(relativeTime)

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const itemStore = useItemStore()

const activeTab = ref('info')
const loading = ref(false)
const saving = ref(false)
const changingPassword = ref(false)

const user = computed(() => authStore.user)
const userStats = ref({ items_count: 0, bids_count: 0, wins_count: 0 })
const myItems = ref<any[]>([])
const myBids = ref<any[]>([])

const tabs = [
  { id: 'info', label: '基本信息', icon: User },
  { id: 'items', label: '我的拍卖品', icon: Goods },
  { id: 'bids', label: '我的出价', icon: ChatLineSquare },
]

const profileFormRef = ref<FormInstance>()
void profileFormRef
const profileForm = reactive({
  username: '',
  email: '',
  avatar_url: '',
})

const profileRules: FormRules = {}

const passwordFormRef = ref<FormInstance>()
const passwordForm = reactive({
  current_password: '',
  new_password: '',
  confirm_password: '',
})

const validateConfirmPassword = (_rule: any, value: any, callback: any) => {
  if (value === '') {
    callback(new Error('请再次输入密码'))
  } else if (value !== passwordForm.new_password) {
    callback(new Error('两次输入密码不一致'))
  } else {
    callback()
  }
}

const passwordRules: FormRules = {
  current_password: [
    { required: true, message: '请输入当前密码', trigger: 'blur' },
  ],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于 6 个字符', trigger: 'blur' },
  ],
  confirm_password: [
    { required: true, validator: validateConfirmPassword, trigger: 'blur' },
  ],
}

const uploadUrl = '/api/upload/'
const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`,
}))

const loadUserStats = async () => {
  try {
    const response = await itemStore.fetchUserStats()
    userStats.value = response
  } catch (error) {
    console.error('Error loading user stats:', error)
  }
}

const loadMyItems = async () => {
  loading.value = true
  try {
    const response = await itemStore.fetchMyItems()
    myItems.value = response.items || []
  } catch (error) {
    console.error('Error loading my items:', error)
  } finally {
    loading.value = false
  }
}

const loadMyBids = async () => {
  loading.value = true
  try {
    const response = await itemStore.fetchMyBids()
    myBids.value = response.bids || []
  } catch (error) {
    console.error('Error loading my bids:', error)
  } finally {
    loading.value = false
  }
}

const saveProfile = async () => {
  saving.value = true
  try {
    await authStore.updateProfile(profileForm)
    ElMessage.success('保存成功')
  } catch (error) {
    console.error('Error saving profile:', error)
  } finally {
    saving.value = false
  }
}

const changePassword = async () => {
  if (!passwordFormRef.value) return

  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      changingPassword.value = true
      try {
        await authStore.changePassword(passwordForm)
        ElMessage.success('密码修改成功')
        passwordFormRef.value?.resetFields()
      } catch (error) {
        console.error('Error changing password:', error)
      } finally {
        changingPassword.value = false
      }
    }
  })
}

const handleAvatarSuccess: UploadProps['onSuccess'] = (response) => {
  if (response.url) {
    profileForm.avatar_url = response.url
  }
}

const beforeAvatarUpload: UploadProps['beforeUpload'] = (rawFile) => {
  if (!rawFile.type.startsWith('image/')) {
    ElMessage.error('只能上传图片文件！')
    return false
  } else if (rawFile.size / 1024 / 1024 > 5) {
    ElMessage.error('图片大小不能超过 5MB！')
    return false
  }
  return true
}

const formatPrice = (price: number) => {
  return price.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const formatTime = (time: string) => {
  return dayjs(time).fromNow()
}

const getStatusText = (status: string) => {
  const statusMap: Record<string, string> = {
    pending: '待开始',
    active: '进行中',
    ended: '已结束',
    cancelled: '已取消',
  }
  return statusMap[status] || status
}

const goToItem = (itemId: string) => {
  router.push(`/items/${itemId}`)
}

watch(() => route.name, (newName) => {
  if (newName === 'MyItems') {
    activeTab.value = 'items'
  } else if (newName === 'MyBids') {
    activeTab.value = 'bids'
  } else if (newName === 'Profile') {
    activeTab.value = 'info'
  }
}, { immediate: true })

onMounted(() => {
  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  profileForm.username = user.value?.username || ''
  profileForm.email = user.value?.email || ''
  profileForm.avatar_url = user.value?.avatar_url || ''

  loadUserStats()
  loadMyItems()
  loadMyBids()
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.profile-page {
  min-height: 100vh;
  background: var(--bg-secondary);
}

.page-header {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
  color: var(--text-white);
  padding: var(--spacing-3xl) 0;
}

.page-header-inner {
  max-width: 1320px;
  margin: 0 auto;
  padding: 0 var(--spacing-lg);
  text-align: center;
}

.page-title {
  font-size: var(--font-size-3xl);
  font-weight: 700;
  margin-bottom: var(--spacing-sm);
}

.page-subtitle {
  font-size: var(--font-size-lg);
  opacity: 0.9;
}

.container {
  max-width: 1320px;
  margin: 0 auto;
  padding: var(--spacing-2xl) var(--spacing-lg);
}

.profile-layout {
  display: grid;
  grid-template-columns: 300px 1fr;
  gap: var(--spacing-xl);
}

.profile-sidebar {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.user-card {
  background: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  padding: var(--spacing-xl);
  text-align: center;
}

.user-avatar-large {
  width: 100px;
  height: 100px;
  border-radius: var(--border-radius-full);
  overflow: hidden;
  background: var(--bg-tertiary);
  margin: 0 auto var(--spacing-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--font-size-3xl);
  color: var(--text-secondary);

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.user-name {
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--spacing-xs);
}

.user-email {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin-bottom: var(--spacing-lg);
}

.user-stats {
  display: flex;
  justify-content: space-around;
  padding-top: var(--spacing-lg);
  border-top: 1px solid var(--border-light);
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--primary-color);
  margin-bottom: var(--spacing-xs);
}

.stat-label {
  font-size: var(--font-size-xs);
  color: var(--text-secondary);
}

.profile-nav {
  background: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  padding: var(--spacing-md);
  display: flex;
  flex-direction: column;
  gap: var(--spacing-xs);
}

.nav-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--border-radius-md);
  cursor: pointer;
  transition: all var(--transition-base);
  color: var(--text-secondary);
  font-weight: 500;

  &:hover {
    background: var(--bg-tertiary);
    color: var(--text-primary);
  }

  &.active {
    background: rgba(255, 107, 107, 0.1);
    color: var(--primary-color);
  }

  .el-icon {
    font-size: var(--font-size-lg);
  }
}

.profile-content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.tab-content {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-lg);
}

.card {
  background: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  padding: var(--spacing-xl);
}

.card-header {
  margin-bottom: var(--spacing-lg);
  padding-bottom: var(--spacing-md);
  border-bottom: 1px solid var(--border-light);

  h3 {
    font-size: var(--font-size-lg);
    font-weight: 600;
    color: var(--text-primary);
  }
}

.profile-form,
.password-form {
  :deep(.el-form-item) {
    margin-bottom: var(--spacing-lg);
  }

  :deep(.el-input__wrapper) {
    border-radius: var(--border-radius-md);
  }
}

.avatar-upload {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.avatar-preview {
  width: 80px;
  height: 80px;
  border-radius: var(--border-radius-full);
  overflow: hidden;
  background: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--font-size-2xl);
  color: var(--text-secondary);

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

.loading-container {
  padding: var(--spacing-xl);
}

.items-list,
.bids-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.item-row,
.bid-row {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-md);
  background: var(--bg-secondary);
  border-radius: var(--border-radius-md);
  cursor: pointer;
  transition: all var(--transition-base);

  &:hover {
    background: var(--bg-tertiary);
    transform: translateX(4px);
  }
}

.item-image {
  width: 80px;
  height: 80px;
  border-radius: var(--border-radius-md);
  overflow: hidden;
  flex-shrink: 0;

  :deep(.el-image) {
    width: 100%;
    height: 100%;
  }
}

.item-info,
.bid-item {
  flex: 1;
  min-width: 0;
}

.item-title {
  font-size: var(--font-size-base);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--spacing-xs);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.item-meta {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  font-size: var(--font-size-sm);
}

.status-badge {
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-sm);
  font-size: var(--font-size-xs);
  font-weight: 600;
  color: var(--text-white);

  &.status-pending {
    background: var(--warning-color);
  }

  &.status-active {
    background: var(--success-color);
  }

  &.status-ended {
    background: var(--info-color);
  }

  &.status-cancelled {
    background: var(--danger-color);
  }
}

.bid-count {
  color: var(--text-light);
}

.bid-time {
  font-size: var(--font-size-sm);
  color: var(--text-light);
}

.item-price,
.bid-amount {
  font-size: var(--font-size-lg);
  font-weight: 700;
  color: var(--primary-color);
  flex-shrink: 0;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  text-align: center;
  color: var(--text-light);

  .el-icon {
    font-size: var(--font-size-4xl);
    margin-bottom: var(--spacing-md);
    opacity: 0.5;
  }

  p {
    font-size: var(--font-size-base);
    margin-bottom: var(--spacing-lg);
  }
}

@include responsive(xs) {
  .profile-layout {
    grid-template-columns: 1fr;
  }

  .user-card {
    padding: var(--spacing-lg);
  }

  .profile-nav {
    flex-direction: row;
    overflow-x: auto;
  }

  .nav-item {
    flex-shrink: 0;
  }

  .item-row,
  .bid-row {
    flex-direction: column;
    align-items: flex-start;
  }

  .item-price,
  .bid-amount {
    width: 100%;
  }
}

@include responsive(sm) {
  .profile-layout {
    grid-template-columns: 280px 1fr;
  }

  .profile-nav {
    flex-direction: column;
  }
}
</style>
