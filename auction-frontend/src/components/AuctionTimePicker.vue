<template>
  <div class="auction-time-picker">
    <div class="time-options">
      <div class="option-header">
        <label class="option-label">
          <span class="required">*</span>
          拍卖时长
        </label>
        <div class="option-hint">拍卖结束后，出价最高者赢得商品</div>
      </div>

      <div class="duration-grid">
        <div
          v-for="duration in durationOptions"
          :key="duration.value"
          class="duration-option"
          :class="{
            active: selectedDuration === duration.value,
            recommended: duration.recommended
          }"
          @click="selectDuration(duration.value)"
        >
          <div class="duration-label">{{ duration.label }}</div>
          <div class="duration-desc">{{ duration.desc }}</div>
          <div v-if="duration.recommended" class="recommended-badge">
            推荐
          </div>
        </div>
      </div>
    </div>

    <div class="custom-time">
      <div class="custom-header">
        <div class="custom-label">自定义结束时间</div>
        <el-switch
          v-model="useCustomTime"
          size="small"
          @change="handleCustomTimeToggle"
        />
      </div>

      <div v-if="useCustomTime" class="custom-controls">
        <el-date-picker
          v-model="customDate"
          type="date"
          placeholder="选择日期"
          :disabled-date="disabledDate"
          class="date-picker"
          @change="updateEndTime"
        />
        <el-time-select
          v-model="customTime"
          start="08:00"
          step="00:30"
          end="22:00"
          placeholder="选择时间"
          class="time-select"
          @change="updateEndTime"
        />
        <div class="time-preview">
          <el-icon><Clock /></el-icon>
          <span>结束时间: {{ formattedEndTime }}</span>
        </div>
      </div>
    </div>

    <div class="time-preview-section">
      <div class="preview-item">
        <el-icon><Calendar /></el-icon>
        <span>开始时间: {{ formattedStartTime }}</span>
      </div>
      <div class="preview-item">
        <el-icon><Clock /></el-icon>
        <span>结束时间: {{ formattedEndTime }}</span>
      </div>
      <div class="preview-item">
        <el-icon><Timer /></el-icon>
        <span>拍卖时长: {{ formattedDuration }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from 'vue'
import { Calendar, Clock, Timer } from '@element-plus/icons-vue'
import dayjs from 'dayjs'

interface DurationOption {
  value: number
  label: string
  desc: string
  recommended?: boolean
}

const props = withDefaults(defineProps<{
  modelValue?: string
  startTime?: Date
}>(), {
  modelValue: '',
  startTime: () => new Date()
})

const emit = defineEmits<{
  'update:modelValue': [value: string]
  'change': [endTime: Date, duration: number]
}>()

const selectedDuration = ref(24 * 3600 * 1000) // 默认1天
const useCustomTime = ref(false)
const customDate = ref('')
const customTime = ref('')

// 持续时间选项
const durationOptions: DurationOption[] = [
  { value: 12 * 3600 * 1000, label: '12小时', desc: '快速拍卖', recommended: true },
  { value: 24 * 3600 * 1000, label: '1天', desc: '标准拍卖', recommended: true },
  { value: 3 * 24 * 3600 * 1000, label: '3天', desc: '周末拍卖' },
  { value: 7 * 24 * 3600 * 1000, label: '7天', desc: '经典拍卖', recommended: true },
  { value: 14 * 24 * 3600 * 1000, label: '14天', desc: '长期拍卖' },
  { value: 30 * 24 * 3600 * 1000, label: '30天', desc: '珍藏品拍卖' }
]

// 计算属性
const startTime = computed(() => props.startTime)
const endTime = computed(() => {
  if (useCustomTime.value && customDate.value && customTime.value) {
    const dateStr = dayjs(customDate.value).format('YYYY-MM-DD')
    return dayjs(`${dateStr} ${customTime.value}`).toDate()
  }
  return new Date(startTime.value.getTime() + selectedDuration.value)
})

const formattedStartTime = computed(() => {
  return dayjs(startTime.value).format('YYYY-MM-DD HH:mm')
})

const formattedEndTime = computed(() => {
  return dayjs(endTime.value).format('YYYY-MM-DD HH:mm')
})

const formattedDuration = computed(() => {
  const duration = endTime.value.getTime() - startTime.value.getTime()
  const days = Math.floor(duration / (24 * 3600 * 1000))
  const hours = Math.floor((duration % (24 * 3600 * 1000)) / (3600 * 1000))

  if (days > 0) {
    return `${days}天${hours > 0 ? ` ${hours}小时` : ''}`
  }
  return `${hours}小时`
})

// 方法
const selectDuration = (duration: number) => {
  selectedDuration.value = duration
  useCustomTime.value = false
  updateEndTime()
}

const handleCustomTimeToggle = (value: boolean) => {
  if (value) {
    // 切换到自定义时间时，设置为当前时间+1天
    customDate.value = dayjs().add(1, 'day').format('YYYY-MM-DD')
    customTime.value = '20:00'
  }
  updateEndTime()
}

const disabledDate = (date: Date) => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)

  // 只能选择今天及以后的日期
  return date < today
}

const updateEndTime = () => {
  emit('update:modelValue', endTime.value.toISOString())
  emit('change', endTime.value, endTime.value.getTime() - startTime.value.getTime())
}

// 初始化
onMounted(() => {
  if (props.modelValue) {
    const modelEndTime = new Date(props.modelValue)
    const modelDuration = modelEndTime.getTime() - startTime.value.getTime()

    // 检查是否匹配预设时长
    const matchedOption = durationOptions.find(opt =>
      Math.abs(opt.value - modelDuration) < 1000 * 60 // 误差在1分钟内
    )

    if (matchedOption) {
      selectedDuration.value = matchedOption.value
    } else {
      useCustomTime.value = true
      customDate.value = dayjs(modelEndTime).format('YYYY-MM-DD')
      customTime.value = dayjs(modelEndTime).format('HH:mm')
    }
  }
  updateEndTime()
})

// 监听变化
watch(() => props.startTime, () => {
  updateEndTime()
}, { deep: true })

// 暴露方法
defineExpose({
  getEndTime: () => endTime.value,
  getDuration: () => endTime.value.getTime() - startTime.value.getTime()
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';
.auction-time-picker {
  width: 100%;
}

.option-header {
  margin-bottom: var(--spacing-md);
}

.option-label {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--el-text-color-primary);
  display: block;
  margin-bottom: var(--spacing-xs);

  .required {
    color: var(--color-error);
    margin-right: 4px;
  }
}

.option-hint {
  font-size: var(--font-size-sm);
  color: var(--el-text-color-secondary);
}

.duration-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-xl);
}

.duration-option {
  padding: var(--spacing-md);
  border: 2px solid var(--el-border-color);
  border-radius: var(--border-radius-lg);
  cursor: pointer;
  transition: all var(--transition-base);
  position: relative;
  background: var(--el-color-white);

  &:hover {
    border-color: var(--color-primary-light);
    transform: translateY(-2px);
    box-shadow: var(--shadow-sm);
  }

  &.active {
    border-color: var(--color-primary);
    background: var(--el-color-primary-light-9);

    .duration-label {
      color: var(--color-primary);
      font-weight: var(--font-weight-semibold);
    }
  }

  &.recommended {
    border-color: var(--color-warning-light);

    &.active {
      border-color: var(--color-warning);
    }
  }
}

.duration-label {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-medium);
  color: var(--el-text-color-primary);
  margin-bottom: 4px;
}

.duration-desc {
  font-size: var(--font-size-xs);
  color: var(--el-text-color-secondary);
}

.recommended-badge {
  position: absolute;
  top: -8px;
  right: 8px;
  background: var(--color-warning);
  color: white;
  font-size: var(--font-size-xs);
  padding: 2px 8px;
  border-radius: var(--border-radius-full);
}

.custom-time {
  margin-bottom: var(--spacing-xl);
  padding: var(--spacing-lg);
  background: var(--el-color-info-light-9);
  border-radius: var(--border-radius-lg);
}

.custom-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-md);
}

.custom-label {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--el-text-color-primary);
}

.custom-controls {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-md);
  align-items: end;
}

.date-picker,
.time-select {
  width: 100%;
}

.time-preview {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  font-size: var(--font-size-sm);
  color: var(--el-text-color-primary);
  padding: var(--spacing-sm);
  background: white;
  border-radius: var(--border-radius-md);
  border: 1px solid var(--el-border-color);
}

.time-preview-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-md);
  padding: var(--spacing-lg);
  background: var(--el-color-success-light-9);
  border-radius: var(--border-radius-lg);
  border: 1px solid var(--el-color-success-light-5);
}

.preview-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  font-size: var(--font-size-sm);
  color: var(--el-text-color-primary);

  .el-icon {
    color: var(--color-success);
  }
}

@include responsive(xs) {
  .duration-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .custom-controls {
    grid-template-columns: 1fr;
  }

  .time-preview-section {
    grid-template-columns: 1fr;
  }
}

@include responsive(sm) {
  .duration-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@include responsive(md) {
  .duration-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}
</style>