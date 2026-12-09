<template>
  <header class="header">
    <div class="header-inner">
      <router-link to="/home" class="logo">
        <div class="logo-icon">
          <el-icon><Goods /></el-icon>
        </div>
        <span>拍卖网站</span>
      </router-link>
      <nav class="nav">
        <router-link to="/home" class="nav-link">首页</router-link>
        <router-link to="/items" class="nav-link">拍卖品</router-link>
        <template v-if="authStore.isAuthenticated">
          <NotificationDropdown />
          <router-link to="/items/create" class="nav-link">发布拍卖</router-link>
          <el-dropdown @command="handleCommand">
            <div class="user-dropdown">
              <div class="avatar">
                <img v-if="authStore.user?.avatar_url" :src="authStore.user.avatar_url" alt="avatar" />
                <el-icon v-else><User /></el-icon>
              </div>
              <span>{{ authStore.user?.username }}</span>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="my-items">我的拍卖品</el-dropdown-item>
                <el-dropdown-item command="my-bids">我的出价</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <router-link to="/login" class="nav-link">登录</router-link>
          <router-link to="/register" class="nav-link">注册</router-link>
        </template>
      </nav>
    </div>
  </header>
</template>

<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Goods, User } from '@element-plus/icons-vue'
import NotificationDropdown from './NotificationDropdown.vue'

const authStore = useAuthStore()
const router = useRouter()

const handleCommand = async (command: string) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'my-items':
      router.push('/my-items')
      break
    case 'my-bids':
      router.push('/my-bids')
      break
    case 'logout':
      await authStore.logout()
      ElMessage.success('退出登录成功')
      router.push('/')
      break
  }
}
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.header {
  position: sticky;
  top: 0;
  z-index: 1000;
  background: var(--bg-primary);
  box-shadow: var(--shadow-sm);
}

.header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 70px;
  padding: 0 var(--spacing-lg);
  max-width: 1320px;
  margin: 0 auto;
}

.logo {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--primary-color);
  text-decoration: none;
  transition: transform var(--transition-base);

  &:hover {
    transform: scale(1.05);
  }
}

.logo-icon {
  width: 40px;
  height: 40px;
  background: var(--primary-color);
  border-radius: var(--border-radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-white);
  font-size: var(--font-size-xl);
}

.nav {
  display: flex;
  align-items: center;
  gap: var(--spacing-lg);
}

.nav-link {
  color: var(--text-secondary);
  text-decoration: none;
  font-weight: 500;
  padding: var(--spacing-sm) var(--spacing-md);
  border-radius: var(--border-radius-md);
  transition: all var(--transition-base);

  &:hover,
  &.active {
    color: var(--primary-color);
    background: rgba(255, 107, 107, 0.1);
  }
}

.user-dropdown {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  cursor: pointer;
  padding: var(--spacing-sm);
  border-radius: var(--border-radius-md);
  transition: background var(--transition-base);

  &:hover {
    background: var(--bg-secondary);
  }
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: var(--border-radius-full);
  overflow: hidden;
  background: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  font-size: var(--font-size-xl);

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
}

@include responsive(xs) {
  .nav {
    display: none;
  }
}

@include responsive(sm) {
  .nav {
    display: flex;
  }
}
</style>
