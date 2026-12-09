<template>
  <div class="loading-state" :class="`loading-${type}`">
    <div v-if="type === 'skeleton'" class="skeleton-container">
      <div
        v-for="i in count"
        :key="i"
        class="skeleton-item"
        :class="`skeleton-${variant}`"
      >
        <div class="skeleton-image shimmer"></div>
        <div class="skeleton-content">
          <div class="skeleton-title shimmer"></div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-text shimmer"></div>
          <div class="skeleton-meta">
            <div class="skeleton-meta-item shimmer"></div>
            <div class="skeleton-meta-item shimmer"></div>
          </div>
          <div class="skeleton-price">
            <div class="skeleton-price-label shimmer"></div>
            <div class="skeleton-price-value shimmer"></div>
          </div>
        </div>
      </div>
    </div>

    <div v-else-if="type === 'spinner'" class="spinner-container">
      <div class="spinner-ring">
        <div class="spinner-ring-inner"></div>
      </div>
      <p v-if="text" class="loading-text">{{ text }}</p>
    </div>

    <div v-else-if="type === 'dots'" class="dots-container">
      <div class="dots">
        <div class="dot" v-for="i in 3" :key="i"></div>
      </div>
      <p v-if="text" class="loading-text">{{ text }}</p>
    </div>

    <div v-else-if="type === 'pulse'" class="pulse-container">
      <div class="pulse-circle"></div>
      <div class="pulse-circle"></div>
      <div class="pulse-circle"></div>
      <p v-if="text" class="loading-text">{{ text }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
interface Props {
  type?: 'skeleton' | 'spinner' | 'dots' | 'pulse'
  variant?: 'card' | 'list' | 'simple'
  count?: number
  text?: string
}

withDefaults(defineProps<Props>(), {
  type: 'skeleton',
  variant: 'card',
  count: 6,
  text: ''
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.loading-state {
  width: 100%;
}

.skeleton-container {
  display: grid;
  gap: var(--spacing-lg);
  animation: fadeIn 0.3s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.skeleton-item {
  background: var(--bg-primary);
  border-radius: var(--border-radius-xl);
  padding: 0;
  overflow: hidden;
  box-shadow: var(--shadow-sm);
  animation: slideInUp 0.4s ease-out both;

  @for $i from 1 through 12 {
    &:nth-child(#{$i}) {
      animation-delay: #{$i * 0.05}s;
    }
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

.skeleton-card {
  display: flex;
  flex-direction: column;
}

.skeleton-list {
  display: flex;
  flex-direction: row;
  gap: var(--spacing-lg);
  align-items: center;
}

.skeleton-simple {
  padding: var(--spacing-lg);
}

.skeleton-image {
  width: 100%;
  padding-top: 56.25%;
  background: linear-gradient(90deg, var(--bg-tertiary) 25%, var(--bg-secondary) 50%, var(--bg-tertiary) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
}

.skeleton-list .skeleton-image {
  width: 200px;
  padding-top: 150px;
  flex-shrink: 0;
}

.skeleton-content {
  padding: var(--spacing-lg);
  flex: 1;
}

.skeleton-title {
  height: 24px;
  background: linear-gradient(90deg, var(--bg-tertiary) 25%, var(--bg-secondary) 50%, var(--bg-tertiary) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--border-radius-sm);
  margin-bottom: var(--spacing-md);
  width: 80%;
}

.skeleton-text {
  height: 16px;
  background: linear-gradient(90deg, var(--bg-tertiary) 25%, var(--bg-secondary) 50%, var(--bg-tertiary) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--border-radius-sm);
  margin-bottom: var(--spacing-sm);
  width: 100%;
}

.skeleton-text:last-of-type {
  width: 60%;
}

.skeleton-meta {
  display: flex;
  gap: var(--spacing-md);
  margin-top: var(--spacing-md);
}

.skeleton-meta-item {
  height: 20px;
  width: 80px;
  background: linear-gradient(90deg, var(--bg-tertiary) 25%, var(--bg-secondary) 50%, var(--bg-tertiary) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--border-radius-sm);
}

.skeleton-price {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-top: var(--spacing-lg);
  padding-top: var(--spacing-md);
  border-top: 1px solid var(--color-border);
}

.skeleton-price-label {
  height: 14px;
  width: 60px;
  background: linear-gradient(90deg, var(--bg-tertiary) 25%, var(--bg-secondary) 50%, var(--bg-tertiary) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--border-radius-sm);
}

.skeleton-price-value {
  height: 28px;
  width: 120px;
  background: linear-gradient(90deg, var(--bg-tertiary) 25%, var(--bg-secondary) 50%, var(--bg-tertiary) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: var(--border-radius-sm);
}

@keyframes shimmer {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}

.spinner-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  gap: var(--spacing-lg);
}

.spinner-ring {
  position: relative;
  width: 60px;
  height: 60px;
}

.spinner-ring-inner {
  width: 100%;
  height: 100%;
  border: 4px solid var(--bg-tertiary);
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.dots-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  gap: var(--spacing-lg);
}

.dots {
  display: flex;
  gap: var(--spacing-sm);
}

.dot {
  width: 12px;
  height: 12px;
  background: var(--color-primary);
  border-radius: 50%;
  animation: bounce 1.4s ease-in-out infinite both;

  &:nth-child(1) {
    animation-delay: -0.32s;
  }

  &:nth-child(2) {
    animation-delay: -0.16s;
  }
}

@keyframes bounce {
  0%, 80%, 100% {
    transform: scale(0);
  }
  40% {
    transform: scale(1);
  }
}

.pulse-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--spacing-3xl);
  gap: var(--spacing-lg);
  position: relative;
}

.pulse-circle {
  position: absolute;
  width: 40px;
  height: 40px;
  background: var(--color-primary);
  border-radius: 50%;
  opacity: 0;

  &:nth-child(1) {
    animation: pulse 1.5s ease-out infinite;
  }

  &:nth-child(2) {
    animation: pulse 1.5s ease-out 0.5s infinite;
  }

  &:nth-child(3) {
    animation: pulse 1.5s ease-out 1s infinite;
  }
}

@keyframes pulse {
  0% {
    transform: scale(0);
    opacity: 0.5;
  }
  100% {
    transform: scale(2);
    opacity: 0;
  }
}

.loading-text {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  font-weight: var(--font-weight-medium);
  animation: fadeIn 0.5s ease-out;
}

@include responsive(xs) {
  .skeleton-list {
    flex-direction: column;
  }

  .skeleton-list .skeleton-image {
    width: 100%;
    padding-top: 56.25%;
  }

  .skeleton-container {
    grid-template-columns: 1fr;
  }
}

@include responsive(sm) {
  .skeleton-container {
    grid-template-columns: repeat(2, 1fr);
  }
}

@include responsive(md) {
  .skeleton-container {
    grid-template-columns: repeat(3, 1fr);
  }
}

@include responsive(lg) {
  .skeleton-container {
    grid-template-columns: repeat(4, 1fr);
  }
}
</style>
