<template>
  <div class="notification-dropdown">
    <el-badge :value="unreadCount" :hidden="unreadCount === 0" :max="99">
      <el-button
        circle
        :icon="Bell"
        @click="toggleDropdown"
      />
    </el-badge>

    <transition name="dropdown">
      <div v-if="isOpen" class="dropdown-content">
        <div class="dropdown-header">
          <h3>通知</h3>
          <el-button
            v-if="unreadCount > 0"
            link
            type="primary"
            @click="markAllAsRead"
          >
            全部标为已读
          </el-button>
        </div>

        <div class="notification-list">
          <div
            v-if="notifications.length > 0"
            class="list-container"
          >
            <div
              v-for="notification in notifications"
              :key="notification.id"
              class="notification-item"
              :class="{ unread: !notification.read }"
              @click="handleNotificationClick(notification)"
            >
              <div class="notification-icon">
                <el-icon v-if="notification.type === 'success'"><SuccessFilled /></el-icon>
                <el-icon v-else-if="notification.type === 'warning'"><WarningFilled /></el-icon>
                <el-icon v-else-if="notification.type === 'error'"><CircleCloseFilled /></el-icon>
                <el-icon v-else><InfoFilled /></el-icon>
              </div>
              <div class="notification-content">
                <div class="notification-title">{{ notification.title }}</div>
                <div class="notification-message">{{ notification.message }}</div>
                <div class="notification-time">{{ formatTime(notification.created_at) }}</div>
              </div>
              <div class="notification-actions">
                <el-button
                  link
                  :icon="Close"
                  @click.stop="removeNotification(notification.id)"
                />
              </div>
            </div>
          </div>
          <div v-else class="empty-state">
            <el-icon><Bell /></el-icon>
            <p>暂无通知</p>
          </div>
        </div>

        <div v-if="notifications.length > 0" class="dropdown-footer">
          <el-button link @click="clearAll">清空通知</el-button>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { Bell, Close, InfoFilled, SuccessFilled, WarningFilled, CircleCloseFilled } from '@element-plus/icons-vue'
import { useNotificationStore } from '@/stores/notification'
import { useWebSocket } from '@/services/websocket'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'

dayjs.extend(relativeTime)

const notificationStore = useNotificationStore()
const { on: wsOn } = useWebSocket()

const isOpen = ref(false)
const clickOutsideHandler = ref<((e: MouseEvent) => void) | null>(null)

const notifications = computed(() => notificationStore.notifications)
const unreadCount = computed(() => notificationStore.unreadCount)

const toggleDropdown = () => {
  isOpen.value = !isOpen.value
}

const handleNotificationClick = (notification: any) => {
  notificationStore.markAsRead(notification.id)
  isOpen.value = false

  if (notification.data?.item_id) {
    window.location.href = `/items/${notification.data.item_id}`
  }
}

const markAllAsRead = () => {
  notificationStore.markAllAsRead()
}

const removeNotification = (id: string) => {
  notificationStore.removeNotification(id)
}

const clearAll = () => {
  notificationStore.clearAll()
  isOpen.value = false
}

const formatTime = (time: string) => {
  return dayjs(time).fromNow()
}

const handleClickOutside = (e: MouseEvent) => {
  const target = e.target as HTMLElement
  if (!target.closest('.notification-dropdown')) {
    isOpen.value = false
  }
}

onMounted(() => {
  clickOutsideHandler.value = handleClickOutside
  document.addEventListener('click', clickOutsideHandler.value)

  wsOn('notification', (data: any) => {
    notificationStore.addNotification({
      title: data.title || '通知',
      message: data.message,
      type: data.type || 'info',
      data: data.data,
    })
  })
})

onUnmounted(() => {
  if (clickOutsideHandler.value) {
    document.removeEventListener('click', clickOutsideHandler.value)
  }
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.notification-dropdown {
  position: relative;
  display: inline-block;
}

.dropdown-content {
  position: absolute;
  top: calc(100% + var(--spacing-sm));
  right: 0;
  width: 380px;
  max-height: 500px;
  background: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-xl);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  z-index: 1000;
}

.dropdown-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--spacing-md) var(--spacing-lg);
  border-bottom: 1px solid var(--border-light);

  h3 {
    font-size: var(--font-size-base);
    font-weight: 600;
    color: var(--text-primary);
    margin: 0;
  }
}

.notification-list {
  flex: 1;
  overflow-y: auto;
}

.list-container {
  display: flex;
  flex-direction: column;
}

.notification-item {
  display: flex;
  gap: var(--spacing-md);
  padding: var(--spacing-md) var(--spacing-lg);
  cursor: pointer;
  transition: background var(--transition-base);
  position: relative;

  &:hover {
    background: var(--bg-tertiary);
  }

  &.unread {
    background: rgba(255, 107, 107, 0.05);

    &::before {
      content: '';
      position: absolute;
      left: 0;
      top: 0;
      bottom: 0;
      width: 3px;
      background: var(--primary-color);
    }
  }
}

.notification-icon {
  flex-shrink: 0;
  width: 36px;
  height: 36px;
  border-radius: var(--border-radius-full);
  background: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);

  .el-icon {
    font-size: var(--font-size-lg);
  }
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-title {
  font-size: var(--font-size-sm);
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--spacing-xs);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.notification-message {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  margin-bottom: var(--spacing-xs);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.notification-time {
  font-size: var(--font-size-xs);
  color: var(--text-light);
}

.notification-actions {
  flex-shrink: 0;
  display: flex;
  align-items: flex-start;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  color: var(--text-light);

  .el-icon {
    font-size: var(--font-size-4xl);
    margin-bottom: var(--spacing-md);
    opacity: 0.3;
  }

  p {
    font-size: var(--font-size-sm);
    margin: 0;
  }
}

.dropdown-footer {
  padding: var(--spacing-md) var(--spacing-lg);
  border-top: 1px solid var(--border-light);
  text-align: center;
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: all var(--transition-base);
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

@include responsive(xs) {
  .dropdown-content {
    width: calc(100vw - var(--spacing-xl));
    max-width: 380px;
    right: var(--spacing-md);
  }
}
</style>
