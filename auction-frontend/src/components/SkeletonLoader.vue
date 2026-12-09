<template>
  <div class="skeleton" :class="[variant, `size-${size}`]">
    <div class="skeleton-shimmer"></div>
    <slot />
  </div>
</template>

<script setup lang="ts">
interface Props {
  variant?: 'text' | 'rectangular' | 'circular' | 'card' | 'list'
  size?: 'small' | 'medium' | 'large'
}

withDefaults(defineProps<Props>(), {
  variant: 'text',
  size: 'medium',
})
</script>

<style scoped lang="scss">
.skeleton {
  position: relative;
  overflow: hidden;
  background: var(--bg-tertiary);
  display: inline-block;
}

.skeleton-shimmer {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent 0%,
    rgba(255, 255, 255, 0.2) 50%,
    transparent 100%
  );
  animation: shimmer 1.5s infinite;
}

@keyframes shimmer {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

.text {
  border-radius: 4px;
  height: 1em;
}

.rectangular {
  border-radius: var(--border-radius-sm);
}

.circular {
  border-radius: 50%;
}

.card {
  border-radius: var(--border-radius-lg);
  padding: var(--spacing-lg);
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: var(--spacing-md);
}

.list {
  border-radius: var(--border-radius-md);
  padding: var(--spacing-md);
  width: 100%;
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.size-small {
  width: 60px;
  height: 20px;

  &.circular {
    width: 24px;
    height: 24px;
  }

  &.rectangular {
    width: 80px;
    height: 40px;
  }

  &.card {
    width: 100%;
    height: 120px;
  }

  &.list {
    width: 100%;
    height: 60px;
  }
}

.size-medium {
  width: 100px;
  height: 24px;

  &.circular {
    width: 40px;
    height: 40px;
  }

  &.rectangular {
    width: 120px;
    height: 60px;
  }

  &.card {
    width: 100%;
    height: 200px;
  }

  &.list {
    width: 100%;
    height: 80px;
  }
}

.size-large {
  width: 200px;
  height: 32px;

  &.circular {
    width: 60px;
    height: 60px;
  }

  &.rectangular {
    width: 200px;
    height: 100px;
  }

  &.card {
    width: 100%;
    height: 300px;
  }

  &.list {
    width: 100%;
    height: 100px;
  }
}
</style>
