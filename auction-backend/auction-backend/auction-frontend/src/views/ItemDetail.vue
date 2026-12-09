<!-- src/views/ItemDetail.vue -->
<template>
  <div class="item-detail-page" v-loading="loading">
    <div class="container">
      <!-- 面包屑导航 -->
      <div class="breadcrumb">
        <el-breadcrumb separator="/">
          <el-breadcrumb-item :to="'/'">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="'/items'">拍卖品</el-breadcrumb-item>
          <el-breadcrumb-item>{{ item?.title || '商品详情' }}</el-breadcrumb-item>
        </el-breadcrumb>
      </div>

      <div class="detail-wrapper">
        <!-- 左侧商品图片区域 -->
        <div class="image-section">
          <!-- 主图 -->
          <div class="main-image">
            <el-image
              :src="mainImage"
              :preview-src-list="imageList"
              fit="cover"
              class="image-preview"
              :zoom-rate="1.2"
              :max-scale="7"
              :min-scale="0.1"
            >
              <template #error>
                <div class="image-error">
                  <el-icon><Picture /></el-icon>
                  <span>图片加载失败</span>
                </div>
              </template>
            </el-image>

            <!-- 图片标记 -->
            <div v-if="item?.status === 'active'" class="image-badge">
              <el-tag type="success" effect="dark" size="large">
                <el-icon><Fire /></el-icon> 竞拍中
              </el-tag>
            </div>
            <div v-if="isEndingSoon" class="image-badge ending-soon">
              <el-tag type="danger" effect="dark" size="large">
                <el-icon><Clock /></el-icon> {{ timeLeft.days }}天{{ timeLeft.hours }}时{{ timeLeft.minutes }}分后结束
              </el-tag>
            </div>
          </div>

          <!-- 缩略图列表 -->
          <div class="thumbnail-list">
            <div
              v-for="(img, index) in imageList"
              :key="index"
              class="thumbnail-item"
              :class="{ active: activeImageIndex === index }"
              @click="activeImageIndex = index"
            >
              <el-image
                :src="img"
                fit="cover"
                class="thumbnail-image"
              >
                <template #error>
                  <div class="thumbnail-error">
                    <el-icon><Picture /></el-icon>
                  </div>
                </template>
              </el-image>
            </div>

            <!-- 如果没有图片，显示占位图 -->
            <div v-if="imageList.length === 0" class="thumbnail-item">
              <div class="no-image">
                <el-icon><Picture /></el-icon>
              </div>
            </div>
          </div>

          <!-- 分享和收藏 -->
          <div class="action-buttons">
            <el-button type="info" plain :icon="Star" @click="toggleFavorite">
              {{ isFavorite ? '已收藏' : '收藏商品' }}
            </el-button>
            <el-button type="info" plain :icon="Share" @click="shareItem">
              分享
            </el-button>
            <el-button type="info" plain :icon="Warning" @click="reportItem">
              举报
            </el-button>
          </div>
        </div>

        <!-- 右侧商品信息区域 -->
        <div class="info-section">
          <!-- 商品标题和分类 -->
          <div class="item-header">
            <el-tag type="info" size="small" class="category-tag">
              {{ getCategoryText(item?.category || '') }}
            </el-tag>
            <h1 class="item-title">{{ item?.title || '商品标题' }}</h1>

            <!-- 商品状态和浏览量 -->
            <div class="item-meta">
              <div class="status-badges">
                <el-tag :type="getStatusType(item?.status || '')" size="small">
                  {{ getStatusText(item?.status || '') }}
                </el-tag>
                <el-tag type="info" size="small" v-if="item?.bid_count > 0">
                  <el-icon><ShoppingBag /></el-icon> {{ item?.bid_count }}次出价
                </el-tag>
              </div>
              <div class="view-count">
                <el-icon><View /></el-icon>
                <span>{{ item?.view_count || 0 }} 次浏览</span>
              </div>
            </div>
          </div>

          <!-- 价格信息 -->
          <div class="price-section">
            <div class="current-price">
              <span class="label">当前价格：</span>
              <span class="price">¥{{ item?.current_price || 0 }}</span>
              <span class="unit">元</span>
            </div>

            <div class="price-details">
              <div class="price-item">
                <span class="label">起拍价格：</span>
                <span class="value">¥{{ item?.starting_price || 0 }}</span>
              </div>
              <div class="price-item">
                <span class="label">加价幅度：</span>
                <span class="value">¥{{ item?.bid_increment || 50 }}/次</span>
              </div>
              <div class="price-item">
                <span class="label">保证金：</span>
                <span class="value">¥{{ Math.round((item?.starting_price || 0) * 0.1) }}</span>
              </div>
            </div>
          </div>

          <!-- 拍卖时间 -->
          <div class="time-section">
            <el-card shadow="never" class="time-card">
              <template #header>
                <div class="card-header">
                  <el-icon><Clock /></el-icon>
                  <span>拍卖时间</span>
                </div>
              </template>

              <div class="time-grid">
                <div class="time-item">
                  <span class="label">开始时间：</span>
                  <span class="value">{{ formatDateTime(item?.start_time) }}</span>
                </div>
                <div class="time-item">
                  <span class="label">结束时间：</span>
                  <span class="value">{{ formatDateTime(item?.end_time) }}</span>
                </div>
                <div class="time-item" v-if="timeLeft.total > 0">
                  <span class="label">剩余时间：</span>
                  <span class="value highlight">
                    <el-icon><Timer /></el-icon>
                    {{ formatTimeLeft }}
                  </span>
                </div>
                <div class="time-item" v-else>
                  <span class="label">拍卖状态：</span>
                  <span class="value ended">已结束</span>
                </div>
              </div>

              <!-- 倒计时进度条 -->
              <div v-if="timeLeft.total > 0" class="countdown-progress">
                <div class="progress-info">
                  <span>距离结束还剩</span>
                  <span class="countdown-text">{{ formatCountdown }}</span>
                </div>
                <el-progress
                  :percentage="countdownPercentage"
                  :stroke-width="8"
                  :show-text="false"
                  color="#f56c6c"
                />
              </div>
            </el-card>
          </div>

          <!-- 卖家信息 -->
          <div class="seller-section">
            <el-card shadow="never" class="seller-card">
              <template #header>
                <div class="card-header">
                  <el-icon><User /></el-icon>
                  <span>卖家信息</span>
                </div>
              </template>

              <div class="seller-info">
                <el-avatar :size="60" :src="item?.seller?.avatar_url" class="seller-avatar">
                  {{ item?.seller?.username?.charAt(0) || '?' }}
                </el-avatar>
                <div class="seller-details">
                  <div class="seller-name">
                    <h3>{{ item?.seller?.username || '未知卖家' }}</h3>
                    <el-tag type="success" size="small" v-if="sellerRating > 4.5">
                      <el-icon><Star /></el-icon> 优质卖家
                    </el-tag>
                  </div>
                  <div class="seller-stats">
                    <div class="stat-item">
                      <span class="label">信用评分：</span>
                      <span class="value">
                        <el-rate
                          v-model="sellerRating"
                          disabled
                          show-score
                          text-color="#ff9900"
                          score-template="{value}"
                          class="rating-stars"
                        />
                      </span>
                    </div>
                    <div class="stat-item">
                      <span class="label">成交次数：</span>
                      <span class="value">{{ sellerStats.sales || 0 }}</span>
                    </div>
                    <div class="stat-item">
                      <span class="label">好评率：</span>
                      <span class="value">{{ sellerStats.rating || '0%' }}</span>
                    </div>
                  </div>
                </div>
              </div>

              <div class="seller-actions">
                <el-button type="primary" plain :icon="ChatDotRound" @click="contactSeller">
                  联系卖家
                </el-button>
                <el-button type="info" plain :icon="OfficeBuilding" @click="viewSellerItems">
                  查看该卖家其他商品
                </el-button>
              </div>
            </el-card>
          </div>

          <!-- 出价区域 -->
          <div class="bid-section" v-if="item?.status === 'active'">
            <el-card shadow="never" class="bid-card">
              <template #header>
                <div class="card-header">
                  <el-icon><PriceTag /></el-icon>
                  <span>立即出价</span>
                </div>
              </template>

              <div class="bid-content">
                <!-- 当前最高出价 -->
                <div class="current-bid">
                  <div class="bid-label">当前最高出价：</div>
                  <div class="bid-amount">¥{{ highestBid || item?.current_price || 0 }}</div>
                  <div class="bid-user" v-if="highestBidder">
                    出价者：{{ highestBidder }}
                  </div>
                </div>

                <!-- 出价按钮组 -->
                <div class="quick-bid">
                  <div class="quick-bid-title">快速出价：</div>
                  <div class="bid-buttons">
                    <el-button
                      v-for="(amount, index) in quickBidAmounts"
                      :key="index"
                      type="primary"
                      plain
                      @click="setBidAmount(amount)"
                      class="bid-button"
                    >
                      +¥{{ amount }}
                    </el-button>
                  </div>
                </div>

                <!-- 自定义出价 -->
                <div class="custom-bid">
                  <div class="custom-bid-title">自定义出价：</div>
                  <div class="bid-input-group">
                    <el-input-number
                      v-model="bidAmount"
                      :min="minBidAmount"
                      :step="item?.bid_increment || 50"
                      size="large"
                      placeholder="请输入出价金额"
                      class="bid-input"
                    />
                    <span class="currency-symbol">元</span>
                  </div>
                  <div class="bid-hint">
                    最低出价：<strong>¥{{ minBidAmount }}</strong>（加价幅度：¥{{ item?.bid_increment || 50 }}）
                  </div>
                </div>

                <!-- 出价确认 -->
                <div class="bid-confirm">
                  <el-button
                    type="danger"
                    size="large"
                    :icon="ShoppingCart"
                    @click="handlePlaceBid"
                    :disabled="!canPlaceBid"
                    class="bid-button-confirm"
                  >
                    {{ bidButtonText }}
                  </el-button>

                  <!-- 保证金提示 -->
                  <div class="deposit-hint">
                    <el-icon><InfoFilled /></el-icon>
                    <span>需要支付¥{{ Math.round((item?.starting_price || 0) * 0.1) }}保证金，拍卖结束后自动退还</span>
                  </div>
                </div>
              </div>
            </el-card>
          </div>

          <!-- 商品描述 -->
          <div class="description-section">
            <el-card shadow="never" class="description-card">
              <template #header>
                <div class="card-header">
                  <el-icon><Document /></el-icon>
                  <span>商品描述</span>
                </div>
              </template>

              <div class="description-content">
                <!-- 商品详情 -->
                <div class="description-text">
                  {{ item?.description || '暂无商品描述' }}
                </div>

                <!-- 商品属性 -->
                <div class="item-attributes">
                  <h4>商品属性</h4>
                  <div class="attributes-grid">
                    <div class="attribute-item">
                      <span class="attr-label">商品编号：</span>
                      <span class="attr-value">{{ item?.id || 'N/A' }}</span>
                    </div>
                    <div class="attribute-item">
                      <span class="attr-label">上架时间：</span>
                      <span class="attr-value">{{ formatDateTime(item?.created_at) }}</span>
                    </div>
                    <div class="attribute-item">
                      <span class="attr-label">最后更新：</span>
                      <span class="attr-value">{{ formatDateTime(item?.updated_at) }}</span>
                    </div>
                    <div class="attribute-item">
                      <span class="attr-label">拍卖类型：</span>
                      <span class="attr-value">限时拍卖</span>
                    </div>
                    <div class="attribute-item">
                      <span class="attr-label">发货方式：</span>
                      <span class="attr-value">快递包邮</span>
                    </div>
                    <div class="attribute-item">
                      <span class="attr-label">商品状况：</span>
                      <span class="attr-value">二手，9成新</span>
                    </div>
                  </div>
                </div>
              </div>
            </el-card>
          </div>
        </div>
      </div>

      <!-- 标签页区域 -->
      <div class="tab-section">
        <el-tabs v-model="activeTab" type="border-card" class="detail-tabs">
          <!-- 出价记录标签页 -->
          <el-tab-pane label="出价记录" name="bids">
            <div class="bid-history">
              <div class="history-header">
                <h3>出价记录（{{ bids.length }}条）</h3>
                <el-button
                  type="primary"
                  text
                  :icon="Refresh"
                  @click="refreshBids"
                  :loading="refreshingBids"
                >
                  刷新
                </el-button>
              </div>

              <!-- 出价表格 -->
              <el-table :data="bids" stripe style="width: 100%">
                <el-table-column prop="amount" label="出价金额" width="150">
                  <template #default="scope">
                    <span class="bid-amount-cell">¥{{ scope.row.amount }}</span>
                  </template>
                </el-table-column>
                <el-table-column prop="bidder.username" label="出价者" width="180">
                  <template #default="scope">
                    <div class="bidder-cell">
                      <el-avatar :size="30" :src="scope.row.bidder?.avatar_url">
                        {{ scope.row.bidder?.username?.charAt(0) || '?' }}
                      </el-avatar>
                      <span class="bidder-name">{{ scope.row.bidder?.username || '匿名用户' }}</span>
                    </div>
                  </template>
                </el-table-column>
                <el-table-column prop="created_at" label="出价时间" width="200">
                  <template #default="scope">
                    {{ formatDateTime(scope.row.created_at) }}
                  </template>
                </el-table-column>
                <el-table-column label="状态" width="120">
                  <template #default="scope">
                    <el-tag :type="scope.row.is_top_bid ? 'success' : 'info'" size="small">
                      {{ scope.row.is_top_bid ? '最高出价' : '已出价' }}
                    </el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="120">
                  <template #default="scope">
                    <el-button type="text" size="small" @click="contactBidder(scope.row.bidder_id)">
                      联系
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>

              <!-- 出价图表 -->
              <div class="bid-chart" v-if="bids.length > 0">
                <h4>出价趋势图</h4>
                <div class="chart-container">
                  <!-- 这里可以集成echarts图表 -->
                  <div class="mock-chart">
                    <div class="chart-bar" v-for="(bid, index) in bids.slice(0, 10)" :key="index"
                         :style="{ height: `${(bid.amount / Math.max(...bids.map(b => b.amount))) * 150}px` }">
                      <div class="bar-label">¥{{ bid.amount }}</div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- 交易规则标签页 -->
          <el-tab-pane label="交易规则" name="rules">
            <div class="rules-content">
              <el-alert title="拍卖规则" type="info" :closable="false" show-icon>
                请仔细阅读以下拍卖规则，参与拍卖即表示您同意遵守这些规则。
              </el-alert>

              <div class="rules-list">
                <div class="rule-item">
                  <el-icon><CircleCheck /></el-icon>
                  <div class="rule-content">
                    <h4>保证金规则</h4>
                    <p>参与拍卖需支付起拍价10%的保证金，拍卖结束后3个工作日内无息退还。</p>
                  </div>
                </div>
                <div class="rule-item">
                  <el-icon><CircleCheck /></el-icon>
                  <div class="rule-content">
                    <h4>出价规则</h4>
                    <p>每次加价不得低于加价幅度，最高出价者胜出，相同价格以先出价者为准。</p>
                  </div>
                </div>
                <div class="rule-item">
                  <el-icon><CircleCheck /></el-icon>
                  <div class="rule-content">
                    <h4>付款规则</h4>
                    <p>拍卖结束后24小时内完成付款，逾期未付款将扣除保证金并重新上架商品。</p>
                  </div>
                </div>
                <div class="rule-item">
                  <el-icon><CircleCheck /></el-icon>
                  <div class="rule-content">
                    <h4>发货规则</h4>
                    <p>收到付款后48小时内发货，默认使用顺丰快递，支持当面交易。</p>
                  </div>
                </div>
                <div class="rule-item">
                  <el-icon><CircleCheck /></el-icon>
                  <div class="rule-content">
                    <h4>退货规则</h4>
                    <p>支持7天无理由退货，商品需保持原状，买家承担退货运费。</p>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- 问答标签页 -->
          <el-tab-pane label="问答咨询" name="qa">
            <div class="qa-content">
              <div class="qa-form">
                <el-input
                  v-model="questionInput"
                  type="textarea"
                  :rows="3"
                  placeholder="有什么问题想咨询卖家？"
                  resize="none"
                  class="question-input"
                />
                <div class="qa-actions">
                  <el-button type="primary" :icon="QuestionFilled" @click="submitQuestion">
                    提交问题
                  </el-button>
                  <el-button :icon="Refresh">刷新问答</el-button>
                </div>
              </div>

              <div class="qa-list">
                <div v-if="questions.length === 0" class="no-qa">
                  <el-empty description="暂无问答，赶快提问吧！" />
                </div>

                <div v-for="(qa, index) in questions" :key="index" class="qa-item">
                  <div class="qa-header">
                    <el-avatar :size="32" :src="qa.userAvatar">
                      {{ qa.userName?.charAt(0) || '?' }}
                    </el-avatar>
                    <div class="qa-user">
                      <div class="user-name">{{ qa.userName }}</div>
                      <div class="qa-time">{{ qa.time }}</div>
                    </div>
                  </div>
                  <div class="qa-question">
                    <strong>问：</strong>{{ qa.question }}
                  </div>
                  <div v-if="qa.answer" class="qa-answer">
                    <div class="answer-header">
                      <el-icon><ChatDotSquare /></el-icon>
                      <span>卖家回复：</span>
                    </div>
                    <div class="answer-content">{{ qa.answer }}</div>
                    <div class="answer-time">{{ qa.answerTime }}</div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>

      <!-- 相关推荐 -->
      <div class="recommend-section">
        <div class="section-header">
          <h3>猜你喜欢</h3>
          <el-button type="text">更多推荐</el-button>
        </div>
        <div class="recommend-list">
          <div v-for="related in relatedItems" :key="related.id" class="recommend-item">
            <el-card shadow="hover" class="recommend-card" @click="viewRelatedItem(related.id)">
              <el-image
                :src="related.image"
                fit="cover"
                class="recommend-image"
              />
              <div class="recommend-info">
                <h4>{{ related.title }}</h4>
                <div class="recommend-price">¥{{ related.price }}</div>
                <div class="recommend-meta">
                  <span>{{ related.bids }}次出价</span>
                  <span>{{ formatTimeLeftShort(related.endTime) }}</span>
                </div>
              </div>
            </el-card>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useItemStore } from '@/stores/item'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Star,
  Share,
  Warning,
  ShoppingBag,
  View,
  Clock,
  Timer,
  User,
  ChatDotRound,
  OfficeBuilding,
  PriceTag,
  ShoppingCart,
  InfoFilled,
  Document,
  Refresh,
  CircleCheck,
  QuestionFilled,
  ChatDotSquare,
  Picture,
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const itemStore = useItemStore()

// 响应式数据
const loading = ref(true)
const item = ref<any>(null)
const bids = ref<any[]>([])
const activeTab = ref('bids')
const activeImageIndex = ref(0)
const bidAmount = ref(0)
const isFavorite = ref(false)
const questionInput = ref('')
const refreshingBids = ref(false)

// 模拟数据
const sellerRating = ref(4.8)
const sellerStats = ref({
  sales: 128,
  rating: '98.5%'
})

const questions = ref([
  {
    id: 1,
    userName: '买家1',
    userAvatar: '',
    question: '商品有发票吗？',
    time: '2026-01-15 14:30',
    answer: '有原购买发票，可以提供复印件',
    answerTime: '2026-01-15 15:45'
  },
  {
    id: 2,
    userName: '买家2',
    userAvatar: '',
    question: '可以当面交易吗？',
    time: '2026-01-14 09:20',
    answer: '支持同城当面交易',
    answerTime: '2026-01-14 10:05'
  }
])

const relatedItems = ref([
  { id: 6, title: 'iPhone 15 Pro', price: 4500, bids: 7, endTime: '2026-01-26T20:00:00Z', image: 'https://images.unsplash.com/photo-1592750475338-74b7b21085ab' },
  { id: 7, title: '佳能相机 EOS R6', price: 12000, bids: 12, endTime: '2026-01-27T18:00:00Z', image: 'https://images.unsplash.com/photo-1516035069371-29a1b244cc32' },
  { id: 8, title: '索尼 PlayStation 5 游戏主机', price: 1800, bids: 5, endTime: '2026-01-24T22:00:00Z', image: 'https://images.unsplash.com/photo-1606144042614-b2417e99c4e3' },
  { id: 9, title: 'MacBook pro 2023', price: 7800, bids: 3, endTime: '2026-01-23T15:00:00Z', image: 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8' }
])

// 快速出价金额
const quickBidAmounts = computed(() => {
  const increment = item.value?.bid_increment || 50
  return [
    increment,
    increment * 2,
    increment * 5,
    increment * 10
  ]
})

// 图片相关
const imageList = computed(() => {
  if (!item.value?.images || item.value.images.length === 0) {
    return ['/images/placeholder.jpg']
  }
  return item.value.images
})

const mainImage = computed(() => {
  return imageList.value[activeImageIndex.value] || '/images/placeholder.jpg'
})

// 倒计时相关计算
const timeLeft = computed(() => {
  if (!item.value?.end_time) return { days: 0, hours: 0, minutes: 0, total: 0 }

  const now = new Date()
  const end = new Date(item.value.end_time)
  const total = end.getTime() - now.getTime()

  if (total <= 0) return { days: 0, hours: 0, minutes: 0, total: 0 }

  const days = Math.floor(total / (1000 * 60 * 60 * 24))
  const hours = Math.floor((total % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  const minutes = Math.floor((total % (1000 * 60 * 60)) / (1000 * 60))

  return { days, hours, minutes, total }
})

const isEndingSoon = computed(() => {
  return timeLeft.value.total > 0 && timeLeft.value.total <= 24 * 60 * 60 * 1000
})

const formatTimeLeft = computed(() => {
  const tl = timeLeft.value
  if (tl.total <= 0) return '已结束'
  return `${tl.days}天${tl.hours}小时${tl.minutes}分钟`
})

const formatCountdown = computed(() => {
  const tl = timeLeft.value
  if (tl.total <= 0) return '00:00:00'
  return `${String(tl.days).padStart(2, '0')}:${String(tl.hours).padStart(2, '0')}:${String(tl.minutes).padStart(2, '0')}`
})

const countdownPercentage = computed(() => {
  if (!item.value?.start_time || !item.value?.end_time) return 0

  const start = new Date(item.value.start_time).getTime()
  const end = new Date(item.value.end_time).getTime()
  const now = new Date().getTime()

  if (now <= start) return 0
  if (now >= end) return 100

  const total = end - start
  const elapsed = now - start
  return Math.round((elapsed / total) * 100)
})

// 出价相关
const highestBid = computed(() => {
  if (bids.value.length > 0) {
    return Math.max(...bids.value.map(b => b.amount))
  }
  return item.value?.current_price || 0
})

const highestBidder = computed(() => {
  if (bids.value.length > 0) {
    const highest = bids.value.reduce((prev, current) =>
      (prev.amount > current.amount) ? prev : current
    )
    return highest.bidder?.username || '匿名用户'
  }
  return null
})

const minBidAmount = computed(() => {
  return highestBid.value + (item.value?.bid_increment || 50)
})

const canPlaceBid = computed(() => {
  return bidAmount.value >= minBidAmount.value && item.value?.status === 'active'
})

const bidButtonText = computed(() => {
  if (!canPlaceBid.value) {
    return `最低出价 ¥${minBidAmount.value}`
  }
  return `立即出价 ¥${bidAmount.value}`
})

// 辅助函数
function getStatusText(status: string) {
  const statusMap: Record<string, string> = {
    'pending': '即将开始',
    'active': '竞拍中',
    'ended': '已结束',
    'cancelled': '已取消'
  }
  return statusMap[status] || status
}

function getStatusType(status: string) {
  const statusTypeMap: Record<string, string> = {
    'pending': 'warning',
    'active': 'success',
    'ended': 'info',
    'cancelled': 'danger'
  }
  return statusTypeMap[status] || 'info'
}

function getCategoryText(category: string) {
  const categoryMap: Record<string, string> = {
    'electronics': '电子产品',
    'gaming': '游戏设备',
    'fashion': '服装配饰',
    'home': '家居用品',
    'collectibles': '收藏品',
    'books': '图书音像',
    'sports': '运动户外',
    'others': '其他'
  }
  return categoryMap[category] || category
}

function formatDateTime(dateString?: string) {
  if (!dateString) return '未知时间'
  try {
    const date = new Date(dateString)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit'
    })
  } catch {
    return dateString
  }
}

function formatTimeLeftShort(endTime: string) {
  const now = new Date()
  const end = new Date(endTime)
  const diff = end.getTime() - now.getTime()

  if (diff <= 0) return '已结束'

  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))

  if (days > 0) return `${days}天后结束`
  if (hours > 0) return `${hours}小时后结束`
  return '即将结束'
}

// 操作方法
function setBidAmount(amount: number) {
  bidAmount.value = minBidAmount.value + amount
}

async function handlePlaceBid() {
  if (!canPlaceBid.value) {
    ElMessage.warning(`出价金额不能低于 ¥${minBidAmount.value}`)
    return
  }

  try {
    // 显示确认弹窗
    const confirmed = await ElMessageBox.confirm(
      `您确定要以 ¥${bidAmount.value} 的价格出价吗？\n需要支付 ¥${Math.round((item.value?.starting_price || 0) * 0.1)} 保证金。`,
      '确认出价',
      {
        confirmButtonText: '确认出价',
        cancelButtonText: '取消',
        type: 'warning',
        center: true,
        closeOnClickModal: false
      }
    )

    if (!confirmed) return

    // 开始出价
    const result = await itemStore.placeBid(item.value!.id, {
      amount: bidAmount.value
    })

    if (result.success) {
      // 更新本地数据
      bids.value.unshift({
        id: result.data.id,
        amount: bidAmount.value,
        bidder: {
          id: 'current_user',
          username: '当前用户',
          avatar_url: ''
        },
        created_at: new Date().toISOString(),
        is_top_bid: true
      })

      // 更新当前最高出价显示
      highestBid.value = bidAmount.value

      // 更新商品信息
      if (item.value) {
        item.value.current_price = bidAmount.value
        item.value.bid_count += 1
        item.value.updated_at = new Date().toISOString()
      }

      // 重置出价输入框
      bidAmount.value = minBidAmount.value

      // 显示成功消息
      ElMessage.success({
        message: '出价成功！您现在是最高出价者',
        type: 'success',
        duration: 3000,
        showClose: true
      })

      // 延迟刷新出价记录
      setTimeout(() => {
        refreshBids()
      }, 500)
    }

  } catch (error: any) {
    if (error === 'cancel' || error === 'close') {
      // 用户取消出价，不做任何处理
      return
    }

    // 显示具体的错误信息
    const errorMessage = error.message || '出价失败，请重试'
    ElMessage.error({
      message: errorMessage,
      duration: 3000,
      showClose: true
    })
  }
}

function toggleFavorite() {
  isFavorite.value = !isFavorite.value
  ElMessage.success(isFavorite.value ? '已添加到收藏' : '已取消收藏')
}

function shareItem() {
  const url = window.location.href
  navigator.clipboard.writeText(url).then(() => {
    ElMessage.success('链接已复制到剪贴板')
  })
}

function reportItem() {
  ElMessageBox.prompt('请输入举报原因', '举报商品', {
    confirmButtonText: '提交举报',
    cancelButtonText: '取消',
    inputType: 'textarea',
    inputPlaceholder: '请详细描述举报原因...'
  }).then(({ value }) => {
    if (value) {
      ElMessage.success('举报已提交，我们会尽快处理')
    }
  })
}

function contactSeller() {
  ElMessage.info('联系卖家功能开发中...')
}

function viewSellerItems() {
  if (item.value?.seller_id) {
    router.push(`/seller/${item.value.seller_id}`)
  }
}

function refreshBids() {
  refreshingBids.value = true
  // 模拟刷新
  setTimeout(() => {
    refreshingBids.value = false
    ElMessage.success('出价记录已刷新')
  }, 1000)
}

function contactBidder(bidderId: string) {
  ElMessage.info(`联系用户 ${bidderId} 功能开发中...`)
}

function submitQuestion() {
  if (!questionInput.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }

  questions.value.unshift({
    id: Date.now(),
    userName: '当前用户',
    userAvatar: '',
    question: questionInput.value,
    time: new Date().toLocaleString('zh-CN'),
    answer: '',
    answerTime: ''
  })

  questionInput.value = ''
  ElMessage.success('问题已提交，等待卖家回复')
}

function viewRelatedItem(id: string) {
  router.push(`/items/${id}`)
}

// 加载数据
async function loadItem() {
  const itemId = route.params.id as string
  console.log('ItemDetail组件挂载，商品ID：', itemId)

  loading.value = true

  try {
    // 尝试从API加载
    console.log('正在加载商品详情...')
    // const response = await itemStore.fetchItemDetail(itemId)
    // item.value = response.data

    // 模拟API延迟
    await new Promise(resolve => setTimeout(resolve, 500))

    // 使用store中的模拟数据
    const foundItem = itemStore.items.find(i => i.id === itemId)
    if (foundItem) {
      item.value = { ...foundItem }
    } else {
      // 如果没有找到，创建一个模拟数据
      item.value = {
        id: itemId,
        title: `商品 ${itemId}`,
        description: '这是一件优质的商品，功能完好，9成新，适合各种场景使用。',
        category: 'electronics',
        images: ['/images/placeholder.jpg'],
        starting_price: 1000,
        current_price: 1200,
        bid_increment: 50,
        start_time: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString(),
        end_time: new Date(Date.now() + 3 * 24 * 60 * 60 * 1000).toISOString(),
        status: 'active',
        seller_id: '1',
        seller: {
          id: '1',
          username: '模拟卖家',
          avatar_url: ''
        },
        bid_count: Math.floor(Math.random() * 20),
        view_count: Math.floor(Math.random() * 200),
        created_at: new Date(Date.now() - 7 * 24 * 60 * 60 * 1000).toISOString(),
        updated_at: new Date().toISOString()
      }
    }

    // 加载出价记录
    await loadBids()

  } catch (error: any) {
    console.error('加载商品详情失败：', error)

    // 使用开发环境示例数据
    console.log('使用开发环境示例数据')

    item.value = {
      id: itemId,
      title: `示例商品 ${itemId}`,
      description: '这是开发环境下的示例商品数据。在实际环境中，这里会显示真实的商品信息。',
      category: 'electronics',
      images: ['/images/placeholder.jpg'],
      starting_price: 3500,
      current_price: 3800,
      bid_increment: 100,
      start_time: '2026-01-01T00:00:00Z',
      end_time: '2026-01-25T14:00:00Z',
      status: 'active',
      seller_id: '1',
      seller: {
        id: '1',
        username: '示例卖家',
        avatar_url: ''
      },
      bid_count: 12,
      view_count: 156,
      created_at: '2026-01-01T00:00:00Z',
      updated_at: '2026-01-01T00:00:00Z'
    }

    // 加载示例出价数据
    bids.value = [
      {
        id: 'bid1',
        amount: 3800,
        bidder: { username: '买家A', avatar_url: '' },
        created_at: '2026-01-18T14:30:00Z',
        is_top_bid: true
      },
      {
        id: 'bid2',
        amount: 3700,
        bidder: { username: '买家B', avatar_url: '' },
        created_at: '2026-01-18T13:45:00Z',
        is_top_bid: false
      },
      {
        id: 'bid3',
        amount: 3650,
        bidder: { username: '买家C', avatar_url: '' },
        created_at: '2026-01-18T11:20:00Z',
        is_top_bid: false
      }
    ]

  } finally {
    loading.value = false
    // 初始化出价金额
    if (item.value) {
      bidAmount.value = minBidAmount.value
    }
  }
}

async function loadBids() {
  try {
    const itemId = route.params.id as string
    // const bidData = await itemStore.fetchItemBids(itemId)
    // bids.value = bidData

    // 模拟出价数据
    bids.value = [
      {
        id: 'bid1',
        amount: item.value?.current_price || 3800,
        bidder: { username: '最高出价者', avatar_url: '' },
        created_at: new Date(Date.now() - 2 * 60 * 60 * 1000).toISOString(),
        is_top_bid: true
      },
      {
        id: 'bid2',
        amount: (item.value?.current_price || 3800) - 100,
        bidder: { username: '竞拍者2', avatar_url: '' },
        created_at: new Date(Date.now() - 3 * 60 * 60 * 1000).toISOString(),
        is_top_bid: false
      },
      {
        id: 'bid3',
        amount: (item.value?.current_price || 3800) - 150,
        bidder: { username: '竞拍者3', avatar_url: '' },
        created_at: new Date(Date.now() - 4 * 60 * 60 * 1000).toISOString(),
        is_top_bid: false
      }
    ]
  } catch (error) {
    console.error('加载出价记录失败：', error)
  }
}

// 监听路由变化
watch(
  () => route.params.id,
  (newId) => {
    if (newId) {
      loadItem()
    }
  }
)

// 组件挂载
onMounted(() => {
  loadItem()
})
</script>

<style scoped>
.item-detail-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  padding: 20px 0;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.breadcrumb {
  margin-bottom: 20px;
}

.detail-wrapper {
  display: flex;
  gap: 30px;
  margin-bottom: 30px;
}

/* 左侧图片区域 */
.image-section {
  flex: 0 0 450px;
}

.main-image {
  position: relative;
  height: 400px;
  border-radius: 12px;
  overflow: hidden;
  margin-bottom: 15px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.15);
  background: white;
}

.image-preview {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.image-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #909399;
  font-size: 14px;
}

.image-error .el-icon {
  font-size: 60px;
  margin-bottom: 10px;
}

.image-badge {
  position: absolute;
  top: 15px;
  left: 15px;
}

.image-badge.ending-soon {
  top: auto;
  bottom: 15px;
  left: 15px;
}

.thumbnail-list {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.thumbnail-item {
  width: 80px;
  height: 80px;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.3s;
  background: white;
}

.thumbnail-item:hover {
  border-color: #409eff;
  transform: translateY(-2px);
}

.thumbnail-item.active {
  border-color: #f56c6c;
}

.thumbnail-image {
  width: 100%;
  height: 100%;
}

.thumbnail-error {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #c0c4cc;
}

.no-image {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f5f7fa;
  color: #909399;
}

.action-buttons {
  display: flex;
  gap: 10px;
}

/* 右侧信息区域 */
.info-section {
  flex: 1;
}

.item-header {
  margin-bottom: 25px;
}

.category-tag {
  margin-bottom: 10px;
}

.item-title {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 15px 0;
  line-height: 1.3;
}

.item-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-badges {
  display: flex;
  gap: 10px;
  align-items: center;
}

.view-count {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #909399;
  font-size: 14px;
}

/* 价格区域 */
.price-section {
  background: linear-gradient(135deg, #fff9f9 0%, #fff 100%);
  border-radius: 12px;
  padding: 25px;
  margin-bottom: 25px;
  border: 1px solid #ffe0e0;
  box-shadow: 0 4px 20px rgba(245, 108, 108, 0.1);
}

.current-price {
  display: flex;
  align-items: baseline;
  margin-bottom: 20px;
}

.current-price .label {
  font-size: 16px;
  color: #606266;
  margin-right: 10px;
}

.current-price .price {
  font-size: 42px;
  font-weight: 700;
  color: #f56c6c;
  line-height: 1;
}

.current-price .unit {
  font-size: 18px;
  color: #f56c6c;
  margin-left: 5px;
}

.price-details {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

.price-item {
  background: white;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid #f0f0f0;
}

.price-item .label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 5px;
}

.price-item .value {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

/* 时间区域 */
.time-section {
  margin-bottom: 25px;
}

.time-card {
  border: 1px solid #e4e7ed;
  border-radius: 12px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #303133;
}

.time-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
  margin-bottom: 20px;
}

.time-item {
  display: flex;
  flex-direction: column;
}

.time-item .label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 5px;
}

.time-item .value {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}

.time-item .value.highlight {
  color: #f56c6c;
  font-weight: 600;
}

.time-item .value.ended {
  color: #909399;
}

.countdown-progress {
  margin-top: 20px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font-size: 14px;
  color: #606266;
}

.countdown-text {
  font-size: 18px;
  font-weight: 700;
  color: #f56c6c;
  font-family: 'Courier New', monospace;
}

/* 卖家信息 */
.seller-section {
  margin-bottom: 25px;
}

.seller-card {
  border: 1px solid #e4e7ed;
  border-radius: 12px;
}

.seller-info {
  display: flex;
  gap: 20px;
  align-items: center;
  margin-bottom: 20px;
}

.seller-avatar {
  flex-shrink: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  font-weight: bold;
  color: white;
}

.seller-details {
  flex: 1;
}

.seller-name {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 15px;
}

.seller-name h3 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.seller-stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

.stat-item {
  background: #f5f7fa;
  padding: 10px;
  border-radius: 8px;
}

.stat-item .label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 5px;
}

.stat-item .value {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.rating-stars {
  display: inline-block;
}

.seller-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}

/* 出价区域 */
.bid-section {
  margin-bottom: 25px;
}

.bid-card {
  border: 1px solid #e4e7ed;
  border-radius: 12px;
}

.bid-content {
  padding: 5px;
}

.current-bid {
  text-align: center;
  padding: 20px;
  background: linear-gradient(135deg, #fdfcfb 0%, #f5f7fa 100%);
  border-radius: 8px;
  margin-bottom: 25px;
}

.bid-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 10px;
}

.bid-amount {
  font-size: 36px;
  font-weight: 700;
  color: #f56c6c;
  line-height: 1;
  margin-bottom: 10px;
}

.bid-user {
  font-size: 14px;
  color: #606266;
}

.quick-bid {
  margin-bottom: 25px;
}

.quick-bid-title {
  font-size: 14px;
  color: #606266;
  margin-bottom: 15px;
  font-weight: 500;
}

.bid-buttons {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
}

.bid-button {
  height: 48px;
  font-size: 16px;
  font-weight: 600;
}

.custom-bid {
  margin-bottom: 25px;
}

.custom-bid-title {
  font-size: 14px;
  color: #606266;
  margin-bottom: 15px;
  font-weight: 500;
}

.bid-input-group {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.bid-input {
  flex: 1;
}

.bid-input :deep(.el-input__inner) {
  height: 48px;
  font-size: 18px;
  text-align: center;
}

.currency-symbol {
  font-size: 18px;
  color: #303133;
  font-weight: 500;
}

.bid-hint {
  font-size: 12px;
  color: #909399;
  text-align: center;
}

.bid-confirm {
  text-align: center;
}

.bid-button-confirm {
  width: 100%;
  height: 56px;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 15px;
}

.deposit-hint {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-size: 12px;
  color: #e6a23c;
  background: #fdf6ec;
  padding: 8px;
  border-radius: 4px;
}

/* 商品描述 */
.description-section {
  margin-bottom: 30px;
}

.description-card {
  border: 1px solid #e4e7ed;
  border-radius: 12px;
}

.description-content {
  line-height: 1.8;
  color: #606266;
}

.description-text {
  margin-bottom: 25px;
  font-size: 15px;
  white-space: pre-line;
}

.item-attributes {
  background: #f9fafc;
  border-radius: 8px;
  padding: 20px;
  margin-top: 20px;
}

.item-attributes h4 {
  margin: 0 0 15px 0;
  color: #303133;
  font-size: 16px;
}

.attributes-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

@media (max-width: 992px) {
  .attributes-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .attributes-grid {
    grid-template-columns: 1fr;
  }
}

.attribute-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
  border: 1px solid #f0f0f0;
}

.attr-label {
  color: #909399;
  font-size: 13px;
}

.attr-value {
  color: #303133;
  font-weight: 500;
  font-size: 13px;
}

/* 标签页区域 */
.tab-section {
  margin-bottom: 30px;
}

.detail-tabs {
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.detail-tabs :deep(.el-tabs__header) {
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
  margin: 0;
}

.detail-tabs :deep(.el-tabs__nav-wrap) {
  padding: 0 20px;
}

.detail-tabs :deep(.el-tabs__item) {
  font-weight: 600;
  padding: 0 20px;
  height: 48px;
  line-height: 48px;
}

/* 出价记录 */
.bid-history {
  padding: 20px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.history-header h3 {
  margin: 0;
  color: #303133;
}

.bid-amount-cell {
  color: #f56c6c;
  font-weight: 600;
  font-size: 16px;
}

.bidder-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.bidder-name {
  font-weight: 500;
}

/* 出价图表 */
.bid-chart {
  margin-top: 30px;
}

.bid-chart h4 {
  margin: 0 0 20px 0;
  color: #303133;
}

.chart-container {
  height: 200px;
  background: #f9fafc;
  border-radius: 8px;
  padding: 20px;
}

.mock-chart {
  display: flex;
  align-items: flex-end;
  justify-content: space-around;
  height: 100%;
  gap: 10px;
}

.chart-bar {
  flex: 1;
  background: linear-gradient(to top, #409eff, #79bbff);
  border-radius: 4px 4px 0 0;
  position: relative;
  min-height: 20px;
  transition: height 0.3s;
}

.bar-label {
  position: absolute;
  top: -25px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 12px;
  color: #606266;
  white-space: nowrap;
}

/* 交易规则 */
.rules-content {
  padding: 20px;
}

.rules-list {
  margin-top: 20px;
}

.rule-item {
  display: flex;
  gap: 15px;
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
}

.rule-item:last-child {
  border-bottom: none;
}

.rule-item .el-icon {
  color: #67c23a;
  font-size: 24px;
  flex-shrink: 0;
  margin-top: 2px;
}

.rule-content h4 {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 16px;
}

.rule-content p {
  margin: 0;
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

/* 问答咨询 */
.qa-content {
  padding: 20px;
}

.qa-form {
  margin-bottom: 30px;
}

.question-input {
  margin-bottom: 15px;
}

.qa-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.qa-list {
  max-height: 500px;
  overflow-y: auto;
  padding-right: 10px;
}

.no-qa {
  padding: 40px 0;
}

.qa-item {
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  background: #fafafa;
  border-radius: 8px;
  margin-bottom: 15px;
}

.qa-item:last-child {
  border-bottom: none;
}

.qa-header {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 15px;
}

.qa-user {
  flex: 1;
}

.user-name {
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.qa-time {
  font-size: 12px;
  color: #909399;
}

.qa-question {
  background: white;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 15px;
  border-left: 4px solid #409eff;
}

.qa-question strong {
  color: #303133;
}

.qa-answer {
  background: #f0f9ff;
  padding: 15px;
  border-radius: 8px;
  border-left: 4px solid #67c23a;
}

.answer-header {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #67c23a;
  font-weight: 600;
  margin-bottom: 10px;
}

.answer-content {
  color: #606266;
  line-height: 1.6;
  margin-bottom: 8px;
}

.answer-time {
  font-size: 12px;
  color: #909399;
  text-align: right;
}

/* 相关推荐 */
.recommend-section {
  background: white;
  border-radius: 12px;
  padding: 25px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.section-header h3 {
  margin: 0;
  color: #303133;
  font-size: 20px;
}

.recommend-list {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

@media (max-width: 1200px) {
  .recommend-list {
    grid-template-columns: repeat(3, 1fr);
  }
}

@media (max-width: 768px) {
  .recommend-list {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 576px) {
  .recommend-list {
    grid-template-columns: 1fr;
  }
}

.recommend-item {
  cursor: pointer;
}

.recommend-card {
  border-radius: 8px;
  transition: all 0.3s;
  border: 1px solid #f0f0f0;
}

.recommend-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.recommend-image {
  height: 150px;
  width: 100%;
}

.recommend-info {
  padding: 15px;
}

.recommend-info h4 {
  margin: 0 0 10px 0;
  font-size: 14px;
  color: #303133;
  line-height: 1.4;
  height: 40px;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.recommend-price {
  color: #f56c6c;
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 8px;
}

.recommend-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
}

/* 响应式设计 */
@media (max-width: 992px) {
  .detail-wrapper {
    flex-direction: column;
  }

  .image-section {
    flex: none;
    width: 100%;
  }

  .price-details {
    grid-template-columns: repeat(2, 1fr);
  }

  .seller-stats {
    grid-template-columns: repeat(2, 1fr);
  }

  .bid-buttons {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .container {
    padding: 0 15px;
  }

  .item-title {
    font-size: 24px;
  }

  .current-price .price {
    font-size: 36px;
  }

  .price-details,
  .seller-stats,
  .attributes-grid {
    grid-template-columns: 1fr;
  }

  .time-grid {
    grid-template-columns: 1fr;
  }

  .bid-buttons {
    grid-template-columns: 1fr;
  }
}

/* 自定义滚动条 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}

/* 动画效果 */
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.item-detail-page {
  animation: fadeIn 0.5s ease-out;
}

.item-card, .bid-card, .description-card, .seller-card, .time-card {
  animation: fadeIn 0.3s ease-out;
}

/* 悬停效果 */
.el-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
  transition: all 0.3s;
}

.el-button:active {
  transform: translateY(0);
}

/* 加载状态美化 */
:deep(.el-loading-mask) {
  background-color: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(4px);
}

:deep(.el-loading-spinner) {
  background: rgba(255, 255, 255, 0.8);
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

:deep(.el-loading-spinner .circular) {
  width: 50px;
  height: 50px;
}

:deep(.el-loading-spinner .path) {
  stroke: #409eff;
  stroke-width: 4;
}
</style>