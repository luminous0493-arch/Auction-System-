<template>
  <div class="bid-history">
    <div class="bid-history-header">
      <h3>出价记录</h3>
      <span class="bid-count">{{ bids.length }} 次出价</span>
    </div>
    <div v-if="bids.length > 0" class="bid-list">
      <div
        v-for="(bid, index) in sortedBids"
        :key="bid.id"
        class="bid-item"
        :class="{ 'top-bid': bid.is_top_bid, 'winner': bid.is_winner }"
      >
        <div class="bid-rank">
          <span v-if="bid.is_winner" class="rank-badge winner">🏆</span>
          <span v-else-if="bid.is_top_bid" class="rank-badge top">🔥</span>
          <span v-else class="rank-number">{{ index + 1 }}</span>
        </div>
        <div class="bid-user">
          <div class="user-avatar">
            <img v-if="bid.bidder?.avatar_url" :src="bid.bidder.avatar_url" alt="avatar" />
            <el-icon v-else><User /></el-icon>
          </div>
          <div class="user-info">
            <div class="user-name">{{ bid.bidder?.username || '匿名用户' }}</div>
            <div class="bid-time">{{ formatTime(bid.created_at) }}</div>
          </div>
        </div>
        <div class="bid-amount price">¥{{ formatPrice(bid.amount) }}</div>
      </div>
    </div>
    <div v-else class="empty-bids">
      <el-icon><ChatDotRound /></el-icon>
      <p>暂无出价记录</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { Bid } from '@/types'
import dayjs from 'dayjs'
import relativeTime from 'dayjs/plugin/relativeTime'
import { User, ChatDotRound } from '@element-plus/icons-vue'

dayjs.extend(relativeTime)

interface Props {
  bids: Bid[]
}

const props = defineProps<Props>()

const sortedBids = computed(() => {
  return [...props.bids].sort((a, b) => b.amount - a.amount)
})

const formatPrice = (price: number) => {
  return price.toLocaleString('zh-CN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

const formatTime = (time: string) => {
  return dayjs(time).fromNow()
}
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.bid-history {
  background: var(--bg-primary);
  border-radius: var(--border-radius-lg);
  box-shadow: var(--shadow-md);
  padding: var(--spacing-lg);
}

.bid-history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-lg);
  padding-bottom: var(--spacing-md);
  border-bottom: 1px solid var(--border-light);

  h3 {
    font-size: var(--font-size-lg);
    font-weight: 600;
    color: var(--text-primary);
  }

  .bid-count {
    font-size: var(--font-size-sm);
    color: var(--text-secondary);
  }
}

.bid-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
  max-height: 400px;
  overflow-y: auto;
}

.bid-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-md);
  border-radius: var(--border-radius-md);
  transition: all var(--transition-base);

  &:hover {
    background: var(--bg-secondary);
  }

  &.top-bid {
    background: rgba(255, 107, 107, 0.05);
    border: 1px solid rgba(255, 107, 107, 0.2);
  }

  &.winner {
    background: rgba(81, 207, 102, 0.05);
    border: 1px solid rgba(81, 207, 102, 0.2);
  }
}

.bid-rank {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.rank-badge {
  font-size: var(--font-size-lg);
}

.rank-number {
  width: 24px;
  height: 24px;
  background: var(--bg-tertiary);
  border-radius: var(--border-radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: var(--font-size-sm);
  font-weight: 600;
  color: var(--text-secondary);
}

.bid-user {
  flex: 1;
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
}

.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: var(--border-radius-full);
  overflow: hidden;
  background: var(--bg-tertiary);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;

  img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }

  .el-icon {
    font-size: var(--font-size-lg);
    color: var(--text-secondary);
  }
}

.user-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: var(--font-size-sm);
  font-weight: 600;
  color: var(--text-primary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.bid-time {
  font-size: var(--font-size-xs);
  color: var(--text-light);
  margin-top: 2px;
}

.bid-amount {
  font-size: var(--font-size-lg);
  font-weight: 700;
  color: var(--primary-color);
  flex-shrink: 0;
}

.empty-bids {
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
    font-size: var(--font-size-sm);
  }
}

@include responsive(xs) {
  .bid-item {
    padding: var(--spacing-sm);
  }

  .user-name {
    font-size: var(--font-size-xs);
  }

  .bid-amount {
    font-size: var(--font-size-base);
  }
}
</style>
