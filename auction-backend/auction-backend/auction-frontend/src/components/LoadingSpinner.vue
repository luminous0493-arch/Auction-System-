<template>
  <div class="loading-spinner" :class="`size-${size}`">
    <div class="spinner">
      <div class="spinner-blade" v-for="i in 12" :key="i" :style="{ animationDelay: `${i * 0.1}s` }"></div>
    </div>
    <div v-if="text" class="loading-text">{{ text }}</div>
  </div>
</template>

<script setup lang="ts">
interface Props {
  size?: 'small' | 'medium' | 'large'
  text?: string
}

withDefaults(defineProps<Props>(), {
  size: 'medium',
  text: '',
})
</script>

<style scoped lang="scss">
.loading-spinner {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-md);
}

.spinner {
  position: relative;
  width: 100%;
  height: 100%;
}

.spinner-blade {
  position: absolute;
  left: 44.5%;
  top: 37%;
  width: 10%;
  height: 25%;
  border-radius: 50%/20%;
  animation: spinner-fade 1s linear infinite;
  background: var(--primary-color);
}

@keyframes spinner-fade {
  0% {
    opacity: 1;
  }
  100% {
    opacity: 0.25;
  }
}

.size-small {
  .spinner {
    width: 24px;
    height: 24px;
  }

  .spinner-blade {
    width: 8%;
    height: 20%;
  }
}

.size-medium {
  .spinner {
    width: 40px;
    height: 40px;
  }
}

.size-large {
  .spinner {
    width: 60px;
    height: 60px;
  }

  .spinner-blade {
    width: 12%;
    height: 30%;
  }
}

.loading-text {
  font-size: var(--font-size-sm);
  color: var(--text-secondary);
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 0.6;
  }
  50% {
    opacity: 1;
  }
}
</style>
