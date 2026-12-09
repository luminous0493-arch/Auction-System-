<template>
  <div class="empty-state" :class="`empty-${type}`">
    <div class="empty-illustration">
      <div class="empty-circle"></div>
      <el-icon class="empty-icon" :size="iconSize">
        <component :is="icon" />
      </el-icon>
    </div>
    <h3 class="empty-title">{{ title }}</h3>
    <p class="empty-description">{{ description }}</p>
    <div v-if="showAction" class="empty-action">
      <el-button
        :type="buttonType"
        :size="buttonSize"
        @click="handleAction"
        class="empty-btn"
      >
        <el-icon v-if="buttonIcon">
          <component :is="buttonIcon" />
        </el-icon>
        {{ buttonText }}
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import {
  Box,
  Document,
  Search,
  ShoppingBag
} from '@element-plus/icons-vue'

interface Props {
  type?: 'default' | 'no-data' | 'no-results' | 'error' | 'no-items' | 'no-orders'
  title?: string
  description?: string
  showAction?: boolean
  buttonText?: string
  buttonType?: 'primary' | 'success' | 'warning' | 'danger' | 'info'
  buttonIcon?: any
  buttonSize?: 'large' | 'default' | 'small'
}

const props = withDefaults(defineProps<Props>(), {
  type: 'default',
  title: '暂无数据',
  description: '这里暂时没有任何内容',
  showAction: false,
  buttonText: '了解更多',
  buttonType: 'primary',
  buttonSize: 'large'
})

const emit = defineEmits<{
  action: []
}>()

const icon = computed(() => {
  const iconMap: Record<string, any> = {
    'default': Box,
    'no-data': Document,
    'no-results': Search,
    'error': Box,
    'no-items': ShoppingBag,
    'no-orders': Document
  }
  return iconMap[props.type] || Box
})

const iconSize = computed(() => {
  return props.type === 'error' ? 100 : 120
})

const handleAction = () => {
  emit('action')
}
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-4xl) var(--spacing-lg);
  text-align: center;
  background: var(--bg-primary);
  border-radius: var(--border-radius-xl);
  box-shadow: var(--shadow-sm);
  transition: all var(--transition-base);
}

.empty-illustration {
  position: relative;
  margin-bottom: var(--spacing-xl);
  width: 200px;
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-circle {
  position: absolute;
  width: 180px;
  height: 180px;
  border: 3px dashed var(--color-border);
  border-radius: 50%;
  animation: rotate 20s linear infinite;
}

@keyframes rotate {
  from {
    transform: rotate(0deg);
  }
  to {
    transform: rotate(360deg);
  }
}

.empty-icon {
  color: var(--color-text-light);
  opacity: 0.3;
  animation: float 3s ease-in-out infinite;
  z-index: 1;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-10px);
  }
}

.empty-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
  animation: slideInUp 0.5s ease-out 0.2s both;
}

.empty-description {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-xl);
  max-width: 400px;
  line-height: 1.6;
  animation: slideInUp 0.5s ease-out 0.3s both;
}

.empty-action {
  animation: slideInUp 0.5s ease-out 0.4s both;
}

.empty-btn {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  padding: var(--spacing-md) var(--spacing-2xl);
  border-radius: var(--border-radius-full);
  font-weight: var(--font-weight-semibold);
  transition: all var(--transition-base);

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 4px 12px rgba(26, 54, 93, 0.4);
  }
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.empty-no-results {
  .empty-icon {
    color: var(--color-warning);
    opacity: 0.2;
  }

  .empty-circle {
    border-color: var(--color-warning);
    opacity: 0.3;
  }
}

.empty-error {
  .empty-icon {
    color: var(--color-danger);
    opacity: 0.2;
  }

  .empty-circle {
    border-color: var(--color-danger);
    opacity: 0.3;
  }
}

@include responsive(xs) {
  .empty-state {
    padding: var(--spacing-3xl) var(--spacing-md);
  }

  .empty-illustration {
    width: 150px;
    height: 150px;
  }

  .empty-circle {
    width: 130px;
    height: 130px;
  }

  .empty-title {
    font-size: var(--font-size-lg);
  }

  .empty-description {
    font-size: var(--font-size-sm);
    max-width: 300px;
  }

  .empty-btn {
    padding: var(--spacing-sm) var(--spacing-lg);
  }
}
</style>
