<template>
  <div class="countdown" :class="`countdown-${timeStatus}`">
    <div v-if="timeRemaining > 0" class="countdown-items">
      <div class="countdown-item" :class="{ 'item-change': changedDays }">
        <div class="countdown-value">{{ formatTime(days) }}</div>
        <div class="countdown-label">天</div>
      </div>
      <span class="countdown-separator">:</span>
      <div class="countdown-item" :class="{ 'item-change': changedHours }">
        <div class="countdown-value">{{ formatTime(hours) }}</div>
        <div class="countdown-label">时</div>
      </div>
      <span class="countdown-separator">:</span>
      <div class="countdown-item" :class="{ 'item-change': changedMinutes }">
        <div class="countdown-value">{{ formatTime(minutes) }}</div>
        <div class="countdown-label">分</div>
      </div>
      <span class="countdown-separator">:</span>
      <div class="countdown-item" :class="{ 'item-change': changedSeconds, 'seconds-item': true }">
        <div class="countdown-value">{{ formatTime(seconds) }}</div>
        <div class="countdown-label">秒</div>
      </div>
    </div>
    <div v-else class="countdown-ended">
      <el-icon><CircleClose /></el-icon>
      <span>已结束</span>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import dayjs from 'dayjs'
import duration from 'dayjs/plugin/duration'
import relativeTime from 'dayjs/plugin/relativeTime'
import { CircleClose } from '@element-plus/icons-vue'

dayjs.extend(duration)
dayjs.extend(relativeTime)

interface Props {
  endTime: string
}

const props = defineProps<Props>()

const now = ref(Date.now())
let timer: number | null = null

const changedDays = ref(false)
const changedHours = ref(false)
const changedMinutes = ref(false)
const changedSeconds = ref(false)

const timeRemaining = computed(() => {
  const end = dayjs(props.endTime)
  const current = dayjs(now.value)
  const diff = end.diff(current)
  return Math.max(0, diff)
})

const timeStatus = computed(() => {
  if (timeRemaining.value === 0) return 'ended'
  if (timeRemaining.value < 300000) return 'critical'
  if (timeRemaining.value < 3600000) return 'warning'
  return 'normal'
})

const days = computed(() => Math.floor(timeRemaining.value / (1000 * 60 * 60 * 24)))
const hours = computed(() => Math.floor((timeRemaining.value % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60)))
const minutes = computed(() => Math.floor((timeRemaining.value % (1000 * 60 * 60)) / (1000 * 60)))
const seconds = computed(() => Math.floor((timeRemaining.value % (1000 * 60)) / 1000))

const formatTime = (time: number) => {
  return time.toString().padStart(2, '0')
}

watch([days, hours, minutes, seconds], ([newDays, newHours, newMinutes, newSeconds], [oldDays, oldHours, oldMinutes, oldSeconds]) => {
  if (newDays !== oldDays) {
    changedDays.value = true
    setTimeout(() => changedDays.value = false, 300)
  }
  if (newHours !== oldHours) {
    changedHours.value = true
    setTimeout(() => changedHours.value = false, 300)
  }
  if (newMinutes !== oldMinutes) {
    changedMinutes.value = true
    setTimeout(() => changedMinutes.value = false, 300)
  }
  if (newSeconds !== oldSeconds) {
    changedSeconds.value = true
    setTimeout(() => changedSeconds.value = false, 300)
  }
})

onMounted(() => {
  timer = window.setInterval(() => {
    now.value = Date.now()
  }, 1000)
})

onUnmounted(() => {
  if (timer) {
    clearInterval(timer)
  }
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.countdown {
  display: flex;
  align-items: center;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  color: var(--text-white);
}

.countdown-normal {
  color: var(--color-countdown-green);
}

.countdown-warning {
  color: var(--color-countdown-yellow);
}

.countdown-critical {
  color: var(--color-countdown-red);
  animation: countdownPulse 1s ease-in-out infinite;
}

.countdown-items {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
}

.countdown-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  background: rgba(0, 0, 0, 0.6);
  backdrop-filter: blur(4px);
  padding: var(--spacing-xs);
  border-radius: var(--border-radius-sm);
  min-width: 32px;
  text-align: center;
  font-variant-numeric: tabular-nums;
  transition: all var(--transition-base);
}

.countdown-value {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-bold);
  line-height: 1.2;
}

.countdown-label {
  font-size: 10px;
  font-weight: var(--font-weight-normal);
  opacity: 0.8;
  margin-top: 2px;
}

.countdown-item.seconds-item {
  min-width: 36px;
}

.countdown-item.item-change {
  animation: countdownPulse 0.3s ease;
}

.countdown-separator {
  color: var(--text-white);
  font-weight: var(--font-weight-bold);
  animation: separatorBlink 1s ease-in-out infinite;
  font-size: var(--font-size-lg);
}

.countdown-ended {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  color: var(--color-text-light);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  animation: fadeIn 0.5s ease;

  .el-icon {
    font-size: 16px;
  }
}

@keyframes countdownPulse {
  0% {
    transform: scale(1);
  }
  50% {
    transform: scale(1.15);
  }
  100% {
    transform: scale(1);
  }
}

@keyframes separatorBlink {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.3;
  }
}

@include responsive(xs) {
  .countdown-item {
    min-width: 28px;
    padding: var(--spacing-xs) var(--spacing-sm);
  }

  .countdown-value {
    font-size: var(--font-size-sm);
  }

  .countdown-label {
    font-size: 8px;
  }

  .countdown-item.seconds-item {
    min-width: 32px;
  }
}
</style>
