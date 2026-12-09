<template>
  <div class="item-card" @click="goToDetail">
    <div class="item-image-container">
      <div class="item-image">
        <el-image
          :src="item.images[0] || '/placeholder.jpg'"
          :alt="item.title"
          fit="cover"
          lazy
        >
          <template #error>
            <div class="image-error">
              <el-icon><Picture /></el-icon>
            </div>
          </template>
          <template #placeholder>
            <div class="image-placeholder shimmer"></div>
          </template>
        </el-image>
      </div>
      
      <div v-if="item.buy_now_price" class="buy-now-badge">
        <span class="buy-now-text">Buy Now</span>
      </div>
      
      <div class="status-indicator" :class="`status-${item.status}`">
        <div class="status-dot"></div>
      </div>
      
      <div v-if="item.status === 'active'" class="countdown-wrapper">
        <Countdown :end-time="item.end_time" />
      </div>
      
      <div v-if="isEndingSoon" class="ending-soon-badge">
        <span class="ending-text">最后机会</span>
      </div>
    </div>
    
    <div class="item-content">
      <h3 class="item-title">{{ item.title }}</h3>
      <p class="item-description">{{ item.description }}</p>
      
      <div class="item-meta">
        <div class="meta-item">
          <el-icon><User /></el-icon>
          <span>{{ item.seller?.username || '未知' }}</span>
        </div>
        <div class="meta-item">
          <el-icon><View /></el-icon>
          <span>{{ item.bid_count }} 次出价</span>
        </div>
        <div class="meta-item">
          <el-icon><Star /></el-icon>
          <span>{{ item.watch_count || 0 }} 关注</span>
        </div>
      </div>
      
      <div class="item-price-section">
        <div class="price-info">
          <div class="price-label">当前价格</div>
          <div class="price-value" :class="{ 'buy-now-price': item.buy_now_price }">
            ¥{{ formatPrice(item.current_price) }}
          </div>
        </div>
        
        <div v-if="item.buy_now_price" class="buy-now-price-info">
          <div class="buy-now-label">一口价</div>
          <div class="buy-now-value">¥{{ formatPrice(item.buy_now_price) }}</div>
        </div>
      </div>
      
      <div v-if="item.reserve_price && item.current_price < item.reserve_price" class="reserve-price-warning">
        <el-icon><Warning /></el-icon>
        <span>未达保留价</span>
      </div>
      
      <div class="quick-bid-btn">
        <el-icon><Aim /></el-icon>
        <span>快速出价</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import type { Item } from '@/types'
import Countdown from './Countdown.vue'
import { Picture, User, View, Star, Warning, Aim } from '@element-plus/icons-vue'

interface Props {
  item: Item
}

const props = defineProps<Props>()
const router = useRouter()

const isEndingSoon = computed(() => {
  if (props.item.status !== 'active' || !props.item.end_time) return false
  const endTime = new Date(props.item.end_time).getTime()
  const now = Date.now()
  const remaining = endTime - now
  return remaining < 300000 && remaining > 0
})

const goToDetail = () => {
  router.push(`/items/${props.item.id}`)
}

const formatPrice = (price: number) => {
  return price.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.item-card {
  cursor: pointer;
  overflow: hidden;
  transition: all var(--transition-base);
  position: relative;
  background: var(--bg-primary);
  border-radius: var(--border-radius-xl);
  box-shadow: var(--shadow-md);
  border: 2px solid transparent;

  &:hover {
    transform: translateY(-8px);
    box-shadow: var(--shadow-xl);

    .quick-bid-btn {
      opacity: 1;
      transform: translateY(0);
    }

    .item-image {
      transform: scale(1.05);
    }
  }

  &.buy-now-card {
    border-color: var(--color-victory-gold);
    box-shadow: 0 0 0 1px var(--color-victory-gold), var(--shadow-md);
  }
}

.item-image-container {
  position: relative;
  width: 100%;
  padding-top: 56.25%;
  overflow: hidden;
  background: var(--bg-tertiary);
}

.item-image {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  transition: transform var(--transition-slow);

  :deep(.el-image) {
    width: 100%;
    height: 100%;
  }

  .image-error {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--bg-tertiary);
    color: var(--color-text-light);
    font-size: 48px;
  }

  .image-placeholder {
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, var(--bg-tertiary) 25%, var(--bg-secondary) 50%, var(--bg-tertiary) 75%);
    background-size: 200% 100%;
  }
}

.buy-now-badge {
  position: absolute;
  top: var(--spacing-sm);
  left: var(--spacing-sm);
  background: var(--gradient-gold);
  color: var(--text-white);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-bold);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  z-index: 2;
  box-shadow: 0 2px 8px rgba(212, 175, 55, 0.4);
}

.buy-now-text {
  display: block;
}

.status-indicator {
  position: absolute;
  top: var(--spacing-sm);
  right: var(--spacing-sm);
  width: 12px;
  height: 12px;
  border-radius: 50%;
  z-index: 2;
  background: rgba(0, 0, 0, 0.5);
  padding: 2px;
}

.status-dot {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  background: var(--color-text-light);
  transition: background var(--transition-base);
}

.status-indicator.status-active .status-dot {
  background: var(--color-success);
  animation: pulse 2s ease-in-out infinite;
}

.status-indicator.status-pending .status-dot {
  background: var(--color-info);
}

.status-indicator.status-ended .status-dot {
  background: var(--color-text-light);
}

.status-indicator.status-cancelled .status-dot {
  background: var(--color-danger);
}

.countdown-wrapper {
  position: absolute;
  bottom: var(--spacing-sm);
  right: var(--spacing-sm);
  background: rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(8px);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-md);
  z-index: 2;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
}

.ending-soon-badge {
  position: absolute;
  bottom: var(--spacing-sm);
  left: var(--spacing-sm);
  background: var(--gradient-danger);
  color: var(--text-white);
  padding: var(--spacing-xs) var(--spacing-sm);
  border-radius: var(--border-radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-bold);
  z-index: 2;
  animation: countdownPulse 1s ease-in-out infinite;
  box-shadow: 0 2px 8px rgba(255, 107, 107, 0.4);
}

.ending-text {
  display: block;
}

.item-content {
  padding: var(--spacing-lg);
  position: relative;
}

.item-title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-sm);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  white-space: normal;
  min-height: 2.8em;
}

.item-description {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-md);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  text-overflow: ellipsis;
  line-height: 1.5;
  min-height: 2.7em;
}

.item-meta {
  display: flex;
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-md);
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);

  .el-icon {
    font-size: 16px;
    color: var(--color-primary);
  }
}

.item-price-section {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding-top: var(--spacing-md);
  border-top: 1px solid var(--color-border);
  margin-bottom: var(--spacing-md);
}

.price-info {
  flex: 1;
}

.price-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-xs);
  font-weight: var(--font-weight-medium);
}

.price-value {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  color: var(--color-text-primary);
  font-family: var(--font-family-mono);
  line-height: 1.2;
}

.price-value.buy-now-price {
  color: var(--color-victory-gold);
}

.buy-now-price-info {
  text-align: right;
  margin-left: var(--spacing-md);
}

.buy-now-label {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin-bottom: var(--spacing-xs);
  font-weight: var(--font-weight-medium);
}

.buy-now-value {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-bold);
  color: var(--color-victory-gold);
  font-family: var(--font-family-mono);
  line-height: 1.2;
}

.reserve-price-warning {
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  padding: var(--spacing-xs) var(--spacing-sm);
  background: rgba(252, 196, 25, 0.1);
  color: var(--color-warning);
  border-radius: var(--border-radius-sm);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);

  .el-icon {
    font-size: 14px;
  }
}

.quick-bid-btn {
  position: absolute;
  bottom: var(--spacing-lg);
  right: var(--spacing-lg);
  background: var(--gradient-orange);
  color: var(--text-white);
  border: none;
  border-radius: var(--border-radius-full);
  padding: var(--spacing-sm) var(--spacing-md);
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-semibold);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: var(--spacing-xs);
  opacity: 0;
  transform: translateY(10px);
  transition: all var(--transition-base);
  box-shadow: 0 4px 12px rgba(237, 137, 54, 0.4);
  z-index: 3;

  &:hover {
    background: var(--color-auction-orange-dark);
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(237, 137, 54, 0.6);
  }
}

@include responsive(xs) {
  .item-content {
    padding: var(--spacing-md);
  }

  .item-title {
    font-size: var(--font-size-base);
  }

  .item-description {
    font-size: var(--font-size-xs);
  }

  .item-meta {
    gap: var(--spacing-sm);
  }

  .meta-item {
    font-size: var(--font-size-xs);

    .el-icon {
      font-size: 14px;
    }
  }

  .price-value {
    font-size: var(--font-size-xl);
  }

  .buy-now-value {
    font-size: var(--font-size-base);
  }

  .quick-bid-btn {
    opacity: 1;
    transform: translateY(0);
    bottom: var(--spacing-md);
    right: var(--spacing-md);
  }
}

@include responsive(sm) {
  .quick-bid-btn {
    opacity: 0;
    transform: translateY(10px);
  }
}
</style>
