<!-- src/views/Items.vue -->
<template>
  <div class="items-page">
    <div class="container">
      <!-- 页面标题和统计 -->
      <div class="page-header">
        <h1>拍卖品列表</h1>
        <div class="stats">
          <span>找到 <strong>{{ total }}</strong> 个拍卖品</span>
        </div>
      </div>

      <div class="content-wrapper">
        <!-- 左侧筛选栏 -->
        <div class="filter-sidebar">
          <div class="filter-header">
            <h3>筛选条件</h3>
            <el-button type="text" @click="resetFilters" class="reset-btn">
              重置
            </el-button>
          </div>

          <!-- 分类筛选 -->
          <div class="filter-section">
            <h4>分类</h4>
            <div class="category-list">
              <div
                v-for="category in categories"
                :key="category.value"
                class="category-item"
                :class="{ active: selectedCategory === category.value }"
                @click="selectCategory(category.value)"
              >
                <span class="category-name">{{ category.label }}</span>
                <span class="category-count">{{ category.count }}</span>
              </div>
            </div>
          </div>

          <!-- 价格范围 -->
          <div class="filter-section">
            <h4>价格范围</h4>
            <div class="price-range">
              <el-slider
                v-model="priceRange"
                range
                :min="0"
                :max="10000"
                :step="100"
                @change="handlePriceChange"
              />
              <div class="price-display">
                <span>¥{{ priceRange[0] }}</span>
                <span>-</span>
                <span>¥{{ priceRange[1] }}</span>
              </div>
            </div>
          </div>

          <!-- 状态筛选 -->
          <div class="filter-section">
            <h4>拍卖状态</h4>
            <div class="status-list">
              <el-checkbox-group v-model="selectedStatus">
                <el-checkbox label="active">竞拍中</el-checkbox>
                <el-checkbox label="ended">已结束</el-checkbox>
                <el-checkbox label="pending">即将开始</el-checkbox>
              </el-checkbox-group>
            </div>
          </div>
        </div>

        <!-- 右侧商品列表 -->
        <div class="items-main">
          <!-- 排序选项 -->
          <div class="sort-bar">
            <el-select
              v-model="sortBy"
              placeholder="排序方式"
              class="sort-select"
              @change="handleSortChange"
            >
              <el-option label="最新上架" value="newest" />
              <el-option label="价格从低到高" value="price_asc" />
              <el-option label="价格从高到低" value="price_desc" />
              <el-option label="结束时间最近" value="ending_soon" />
              <el-option label="出价次数最多" value="most_bids" />
            </el-select>

            <div class="view-options">
              <el-button
                :type="viewMode === 'grid' ? 'primary' : 'default'"
                size="small"
                @click="viewMode = 'grid'"
              >
                <el-icon><Grid /></el-icon>
              </el-button>
              <el-button
                :type="viewMode === 'list' ? 'primary' : 'default'"
                size="small"
                @click="viewMode = 'list'"
              >
                <el-icon><List /></el-icon>
              </el-button>
            </div>
          </div>

          <!-- 加载状态 -->
          <div v-if="loading" class="loading-state">
            <el-skeleton :rows="6" animated />
          </div>

          <!-- 商品列表 -->
          <div v-else-if="displayItems.length > 0" class="items-container">
            <!-- 网格视图 -->
            <div v-if="viewMode === 'grid'" class="items-grid">
              <div
                v-for="item in displayItems"
                :key="item.id"
                class="item-card"
                @click="viewItemDetail(item.id)"
              >
                <div class="item-image">
                  <img
                    :src="item.images[0] || '/images/placeholder.jpg'"
                    :alt="item.title"
                  />
                  <div class="item-badge" :class="item.status">
                    {{ getStatusText(item.status) }}
                  </div>
                  <div v-if="isEndingSoon(item.end_time)" class="ending-soon">
                    即将结束
                  </div>
                </div>

                <div class="item-content">
                  <div class="item-header">
                    <h3 class="item-title">{{ item.title }}</h3>
                    <div class="item-category">
                      {{ getCategoryText(item.category) }}
                    </div>
                  </div>

                  <p class="item-description">{{ item.description }}</p>

                  <div class="item-meta">
                    <div class="item-price">
                      <div class="current-price">
                        <span class="label">当前价：</span>
                        <span class="value">¥{{ item.current_price }}</span>
                      </div>
                      <div class="starting-price">
                        <span class="label">起拍价：</span>
                        <span class="value">¥{{ item.starting_price }}</span>
                      </div>
                    </div>

                    <div class="item-stats">
                      <div class="stat">
                        <el-icon><View /></el-icon>
                        <span>{{ item.view_count }}</span>
                      </div>
                      <div class="stat">
                        <el-icon><ShoppingBag /></el-icon>
                        <span>{{ item.bid_count }}</span>
                      </div>
                    </div>
                  </div>

                  <div class="item-footer">
                    <div class="seller-info">
                      <el-avatar :size="24" :src="item.seller?.avatar_url">
                        {{ item.seller?.username?.charAt(0) || '?' }}
                      </el-avatar>
                      <span class="seller-name">{{ item.seller?.username || '未知卖家' }}</span>
                    </div>
                    <div class="time-left">
                      <el-icon><Clock /></el-icon>
                      <span>{{ formatTimeLeft(item.end_time) }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 列表视图 -->
            <div v-else class="items-list">
              <div
                v-for="item in displayItems"
                :key="item.id"
                class="item-row"
                @click="viewItemDetail(item.id)"
              >
                <div class="item-row-image">
                  <img
                    :src="item.images[0] || '/images/placeholder.jpg'"
                    :alt="item.title"
                  />
                </div>
                <div class="item-row-content">
                  <div class="item-row-header">
                    <h3>{{ item.title }}</h3>
                    <span class="item-row-status" :class="item.status">
                      {{ getStatusText(item.status) }}
                    </span>
                  </div>
                  <p class="item-row-description">{{ item.description }}</p>
                  <div class="item-row-meta">
                    <div class="item-row-price">
                      <span>当前价：</span>
                      <strong class="price">¥{{ item.current_price }}</strong>
                    </div>
                    <div class="item-row-stats">
                      <span><el-icon><View /></el-icon> {{ item.view_count }}</span>
                      <span><el-icon><ShoppingBag /></el-icon> {{ item.bid_count }}</span>
                    </div>
                  </div>
                  <div class="item-row-footer">
                    <span class="seller">{{ item.seller?.username || '未知卖家' }}</span>
                    <span class="time-left">{{ formatTimeLeft(item.end_time) }}</span>
                  </div>
                </div>
                <div class="item-row-actions">
                  <el-button type="primary" @click.stop="viewItemDetail(item.id)">
                    查看详情
                  </el-button>
                  <el-button type="success" @click.stop="placeBid(item.id)">
                    立即出价
                  </el-button>
                </div>
              </div>
            </div>

            <!-- 分页 -->
            <div class="pagination-wrapper">
              <el-pagination
                v-model:current-page="currentPage"
                :page-size="pageSize"
                :total="total"
                :page-sizes="[12, 24, 48, 96]"
                layout="total, sizes, prev, pager, next, jumper"
                @size-change="handleSizeChange"
                @current-change="handlePageChange"
              />
            </div>
          </div>

          <!-- 空状态 -->
          <div v-else class="empty-state">
            <el-empty description="没有找到符合条件的拍卖品">
              <el-button type="primary" @click="resetFilters">重置筛选条件</el-button>
            </el-empty>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useItemStore } from '@/stores/item'
import {
  Grid,
  List,
  View,
  ShoppingBag,
  Clock
} from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const router = useRouter()
const itemStore = useItemStore()

// 响应式数据
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(12)
const total = ref(0)
const viewMode = ref<'grid' | 'list'>('grid')
const sortBy = ref('newest')

// 筛选条件
const selectedCategory = ref('all')
const selectedStatus = ref(['active'])
const priceRange = ref([0, 10000])
const searchQuery = ref('')

// 分类数据
const categories = computed(() => {
  const categoryMap: Record<string, { label: string, count: number }> = {}

  itemStore.items.forEach(item => {
    if (!categoryMap[item.category]) {
      categoryMap[item.category] = { label: getCategoryText(item.category), count: 0 }
    }
    categoryMap[item.category].count++
  })

  const allCount = itemStore.items.length
  return [
    { value: 'all', label: '全部', count: allCount },
    ...Object.entries(categoryMap).map(([value, data]) => ({
      value,
      label: data.label,
      count: data.count
    }))
  ]
})

// 获取显示的商品（应用筛选和排序）
const displayItems = computed(() => {
  let items = [...itemStore.items]

  // 分类筛选
  if (selectedCategory.value !== 'all') {
    items = items.filter(item => item.category === selectedCategory.value)
  }

  // 状态筛选
  if (selectedStatus.value.length > 0) {
    items = items.filter(item => selectedStatus.value.includes(item.status))
  }

  // 价格筛选
  items = items.filter(item =>
    item.current_price >= priceRange.value[0] &&
    item.current_price <= priceRange.value[1]
  )

  // 搜索筛选
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    items = items.filter(item =>
      item.title.toLowerCase().includes(query) ||
      item.description.toLowerCase().includes(query)
    )
  }

  // 排序
  switch (sortBy.value) {
    case 'price_asc':
      items.sort((a, b) => a.current_price - b.current_price)
      break
    case 'price_desc':
      items.sort((a, b) => b.current_price - a.current_price)
      break
    case 'ending_soon':
      items.sort((a, b) => new Date(a.end_time).getTime() - new Date(b.end_time).getTime())
      break
    case 'most_bids':
      items.sort((a, b) => b.bid_count - a.bid_count)
      break
    case 'newest':
    default:
      items.sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())
      break
  }

  // 分页
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return items.slice(start, end)
})

// 获取状态文本
function getStatusText(status: string) {
  const statusMap: Record<string, string> = {
    'pending': '即将开始',
    'active': '竞拍中',
    'ended': '已结束',
    'cancelled': '已取消'
  }
  return statusMap[status] || status
}

// 获取分类文本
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

// 格式化剩余时间
function formatTimeLeft(endTime: string) {
  const now = new Date()
  const end = new Date(endTime)
  const diff = end.getTime() - now.getTime()

  if (diff <= 0) return '已结束'

  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))

  if (days > 0) return `${days}天${hours}小时`
  if (hours > 0) return `${hours}小时${minutes}分钟`
  return `${minutes}分钟`
}

// 检查是否即将结束（24小时内）
function isEndingSoon(endTime: string) {
  const now = new Date()
  const end = new Date(endTime)
  const diff = end.getTime() - now.getTime()
  return diff > 0 && diff <= 24 * 60 * 60 * 1000
}

// 加载商品数据
async function loadItems() {
  loading.value = true
  try {
    await itemStore.fetchItems({
      page: currentPage.value,
      pageSize: pageSize.value
    })
    total.value = itemStore.total
  } catch (error) {
    ElMessage.error('加载商品失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 选择分类
function selectCategory(category: string) {
  selectedCategory.value = category
  currentPage.value = 1
}

// 重置筛选
function resetFilters() {
  selectedCategory.value = 'all'
  selectedStatus.value = ['active']
  priceRange.value = [0, 10000]
  searchQuery.value = ''
  sortBy.value = 'newest'
  currentPage.value = 1
}

// 价格变化处理
function handlePriceChange(value: number[]) {
  currentPage.value = 1
}

// 排序变化处理
function handleSortChange(value: string) {
  currentPage.value = 1
}

// 分页大小变化
function handleSizeChange(size: number) {
  pageSize.value = size
  currentPage.value = 1
  loadItems()
}

// 页码变化
function handlePageChange(page: number) {
  currentPage.value = page
  loadItems()
}

// 查看商品详情
function viewItemDetail(id: string) {
  router.push(`/items/${id}`)
}

// 出价
function placeBid(id: string) {
  router.push(`/items/${id}`)
}

// 初始化加载
onMounted(() => {
  // 确保有数据
  if (itemStore.items.length === 0) {
    itemStore.initMockData()
  }
  loadItems()
})

// 监听筛选条件变化
watch([selectedCategory, selectedStatus, priceRange, searchQuery], () => {
  currentPage.value = 1
})
</script>

<style scoped>
.items-page {
  min-height: 100vh;
  background-color: #f5f7fa;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 28px;
  color: #303133;
  margin: 0 0 8px 0;
}

.stats {
  color: #606266;
  font-size: 14px;
}

.stats strong {
  color: #f56c6c;
  font-weight: bold;
}

.content-wrapper {
  display: flex;
  gap: 24px;
}

.filter-sidebar {
  width: 240px;
  flex-shrink: 0;
  background: white;
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.filter-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-header h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.reset-btn {
  padding: 0;
  color: #909399;
}

.filter-section {
  margin-bottom: 24px;
}

.filter-section h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #606266;
}

.category-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.category-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.category-item:hover {
  background-color: #f5f7fa;
}

.category-item.active {
  background-color: #ecf5ff;
  color: #409eff;
}

.category-name {
  font-size: 14px;
}

.category-count {
  font-size: 12px;
  color: #909399;
}

.price-range {
  padding: 0 8px;
}

.price-display {
  display: flex;
  justify-content: space-between;
  margin-top: 12px;
  font-size: 12px;
  color: #909399;
}

.status-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.items-main {
  flex: 1;
}

.sort-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  background: white;
  padding: 16px 20px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.sort-select {
  width: 150px;
}

.view-options {
  display: flex;
  gap: 8px;
}

.loading-state {
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.items-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

@media (max-width: 992px) {
  .items-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .items-grid {
    grid-template-columns: 1fr;
  }
  .content-wrapper {
    flex-direction: column;
  }
  .filter-sidebar {
    width: 100%;
  }
}

.item-card {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.item-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.item-image {
  position: relative;
  height: 200px;
  overflow: hidden;
}

.item-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}

.item-card:hover .item-image img {
  transform: scale(1.05);
}

.item-badge {
  position: absolute;
  top: 12px;
  left: 12px;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 12px;
  color: white;
}

.item-badge.active {
  background-color: #67c23a;
}

.item-badge.pending {
  background-color: #e6a23c;
}

.item-badge.ended {
  background-color: #909399;
}

.ending-soon {
  position: absolute;
  bottom: 12px;
  right: 12px;
  padding: 4px 8px;
  background-color: #f56c6c;
  color: white;
  border-radius: 4px;
  font-size: 12px;
}

.item-content {
  padding: 16px;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.item-title {
  flex: 1;
  margin: 0;
  font-size: 16px;
  color: #303133;
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
}

.item-category {
  font-size: 12px;
  color: #909399;
  background: #f5f7fa;
  padding: 2px 8px;
  border-radius: 12px;
  margin-left: 8px;
}

.item-description {
  font-size: 14px;
  color: #606266;
  margin-bottom: 12px;
  line-height: 1.5;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.item-meta {
  margin-bottom: 16px;
}

.item-price {
  margin-bottom: 8px;
}

.current-price {
  display: flex;
  align-items: center;
  gap: 4px;
}

.current-price .label {
  font-size: 12px;
  color: #909399;
}

.current-price .value {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.starting-price {
  font-size: 12px;
  color: #909399;
  text-decoration: line-through;
}

.item-stats {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #606266;
}

.stat {
  display: flex;
  align-items: center;
  gap: 4px;
}

.item-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 12px;
  border-top: 1px solid #f0f0f0;
}

.seller-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.seller-name {
  font-size: 12px;
  color: #606266;
}

.time-left {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #f56c6c;
}

/* 列表视图样式 */
.items-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.item-row {
  display: flex;
  background: white;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.item-row:hover {
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.item-row-image {
  width: 200px;
  flex-shrink: 0;
}

.item-row-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.item-row-content {
  flex: 1;
  padding: 16px;
  display: flex;
  flex-direction: column;
}

.item-row-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.item-row-header h3 {
  margin: 0;
  flex: 1;
  font-size: 16px;
  color: #303133;
}

.item-row-status {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
  color: white;
  margin-left: 8px;
}

.item-row-status.active {
  background-color: #67c23a;
}

.item-row-description {
  flex: 1;
  font-size: 14px;
  color: #606266;
  margin: 8px 0;
  line-height: 1.5;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.item-row-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.item-row-price {
  font-size: 14px;
}

.item-row-price .price {
  font-size: 20px;
  color: #f56c6c;
  font-weight: bold;
  margin-left: 4px;
}

.item-row-stats {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: #606266;
}

.item-row-footer {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
}

.item-row-actions {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  justify-content: center;
  border-left: 1px solid #f0f0f0;
}

.pagination-wrapper {
  background: white;
  padding: 20px;
  border-radius: 8px;
  margin-top: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.empty-state {
  background: white;
  padding: 60px 20px;
  border-radius: 8px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>