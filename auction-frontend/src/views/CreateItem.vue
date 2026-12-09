<template>
  <div class="create-item-page">
    <!-- 顶部进度条 -->
    <div class="progress-bar">
      <div class="progress-steps">
        <div
          v-for="(step, index) in steps"
          :key="step.key"
          class="step-item"
          :class="{
            active: currentStep === index,
            completed: index < currentStep
          }"
          @click="goToStep(index)"
        >
          <div class="step-icon">
            <el-icon v-if="index < currentStep"><Check /></el-icon>
            <span v-else>{{ index + 1 }}</span>
          </div>
          <div class="step-label">{{ step.label }}</div>
        </div>
        <div class="progress-line" :style="progressStyle"></div>
      </div>
    </div>

    <div class="container">
      <div class="form-container">
        <!-- 基本信息 -->
        <section v-show="currentStep === 0" class="form-section">
          <div class="section-header">
            <h2 class="section-title">
              <el-icon><Document /></el-icon>
              商品基本信息
            </h2>
            <div class="section-subtitle">填写商品的基本信息和详细描述</div>
          </div>

          <div class="form-content">
            <el-form
              ref="basicFormRef"
              :model="basicForm"
              :rules="basicRules"
              label-width="120px"
              class="basic-form"
              @submit.prevent
            >
              <!-- 商品标题 -->
              <el-form-item label="商品标题" prop="title" required>
                <el-input
                  v-model="basicForm.title"
                  placeholder="请输入商品标题，吸引买家注意"
                  maxlength="60"
                  show-word-limit
                  clearable
                />
                <div class="form-hint">一个好的标题能吸引更多买家</div>
              </el-form-item>

              <!-- 商品描述 -->
              <el-form-item label="商品描述" prop="description" required>
                <el-input
                  v-model="basicForm.description"
                  type="textarea"
                  :rows="6"
                  placeholder="请详细描述商品信息，包括品牌、型号、规格、使用情况、瑕疵等"
                  maxlength="2000"
                  show-word-limit
                  resize="none"
                />
                <div class="form-hint">详细描述有助于提高成交率</div>
              </el-form-item>

              <!-- 商品分类 -->
              <el-form-item label="商品分类" prop="categoryId" required>
                <CategorySelector
                  v-model="basicForm.categoryId"
                  @change="handleCategoryChange"
                />
              </el-form-item>

              <!-- 商品状态 -->
              <el-form-item label="商品状态" prop="condition" required>
                <el-radio-group v-model="basicForm.condition">
                  <el-radio-button value="new">全新</el-radio-button>
                  <el-radio-button value="like_new">几乎全新</el-radio-button>
                  <el-radio-button value="good">良好</el-radio-button>
                  <el-radio-button value="fair">一般</el-radio-button>
                  <el-radio-button value="poor">较差</el-radio-button>
                </el-radio-group>
              </el-form-item>

              <!-- 品牌型号 -->
              <el-form-item label="品牌型号">
                <el-input
                  v-model="basicForm.brand"
                  placeholder="品牌"
                  class="brand-input"
                  style="margin-bottom: 8px;"
                />
                <el-input
                  v-model="basicForm.model"
                  placeholder="型号"
                  class="model-input"
                />
              </el-form-item>

              <!-- 商品标签 -->
              <el-form-item label="商品标签">
                <el-select
                  v-model="basicForm.tags"
                  multiple
                  filterable
                  allow-create
                  default-first-option
                  placeholder="输入标签，按回车添加"
                  style="width: 100%;"
                >
                  <el-option
                    v-for="tag in popularTags"
                    :key="tag"
                    :label="tag"
                    :value="tag"
                  />
                </el-select>
                <div class="form-hint">标签有助于买家搜索到您的商品</div>
              </el-form-item>
            </el-form>
          </div>
        </section>

        <!-- 图片上传 -->
        <section v-show="currentStep === 1" class="form-section">
          <div class="section-header">
            <h2 class="section-title">
              <el-icon><Picture /></el-icon>
              上传商品图片
            </h2>
            <div class="section-subtitle">上传清晰的商品图片，第一张将作为封面图</div>
          </div>

          <div class="form-content">
            <ImageUploader
              ref="imageUploaderRef"
              v-model="imageForm.images"
              :max-count="8"
              :max-size="10"
              @change="handleImagesChange"
            />

            <div class="upload-tips">
              <div class="tip-item">
                <el-icon><InfoFilled /></el-icon>
                <span>建议上传3-5张清晰图片，包含商品全貌、细节、瑕疵等</span>
              </div>
              <div class="tip-item">
                <el-icon><Warning /></el-icon>
                <span>支持 JPG、PNG、WebP 格式，单张图片不超过10MB</span>
              </div>
            </div>
          </div>
        </section>

        <!-- 拍卖设置 -->
        <section v-show="currentStep === 2" class="form-section">
          <div class="section-header">
            <h2 class="section-title">
              <el-icon><PriceTag /></el-icon>
              设置拍卖信息
            </h2>
            <div class="section-subtitle">设置起拍价、保留价和拍卖时间</div>
          </div>

          <div class="form-content">
            <el-form
              ref="auctionFormRef"
              :model="auctionForm"
              :rules="auctionRules"
              label-width="140px"
              class="auction-form"
            >
              <!-- 起拍价 -->
              <el-form-item label="起拍价" prop="startingPrice" required>
                <el-input-number
                  v-model="auctionForm.startingPrice"
                  :min="1"
                  :max="1000000"
                  :step="100"
                  :precision="0"
                  placeholder="请输入起拍价"
                >
                  <template #prefix>¥</template>
                </el-input-number>
                <div class="form-hint">起拍价越低越容易吸引买家参与</div>
              </el-form-item>

              <!-- 保留价 -->
              <el-form-item label="保留价（可选）" prop="reservePrice">
                <el-input-number
                  v-model="auctionForm.reservePrice"
                  :min="auctionForm.startingPrice"
                  :max="1000000"
                  :step="100"
                  :precision="0"
                  placeholder="可不设置保留价"
                >
                  <template #prefix>¥</template>
                </el-input-number>
                <div class="form-hint">保留价是您可接受的最低成交价，不公开显示</div>
              </el-form-item>

              <!-- 加价幅度 -->
              <el-form-item label="加价幅度" prop="bidIncrement" required>
                <el-select v-model="auctionForm.bidIncrement" placeholder="请选择加价幅度">
                  <el-option
                    v-for="increment in bidIncrements"
                    :key="increment.value"
                    :label="increment.label"
                    :value="increment.value"
                  />
                </el-select>
              </el-form-item>

              <!-- 拍卖时间 -->
              <el-form-item label="拍卖时间" prop="endTime" required>
                <AuctionTimePicker
                  v-model="auctionForm.endTime"
                  :start-time="auctionForm.startTime"
                  @change="handleTimeChange"
                />
              </el-form-item>

              <!-- 运费设置 -->
              <el-form-item label="运费设置" required>
                <el-radio-group v-model="auctionForm.shippingOption">
                  <el-radio value="free">卖家承担运费（包邮）</el-radio>
                  <el-radio value="buyer">买家承担运费</el-radio>
                  <el-radio value="specific">指定运费金额</el-radio>
                </el-radio-group>
              </el-form-item>

              <el-form-item
                v-if="auctionForm.shippingOption === 'specific'"
                label="运费金额"
                prop="shippingCost"
              >
                <el-input-number
                  v-model="auctionForm.shippingCost"
                  :min="0"
                  :max="500"
                  :step="10"
                  :precision="0"
                  placeholder="请输入运费金额"
                >
                  <template #prefix>¥</template>
                </el-input-number>
              </el-form-item>

              <!-- 发货地区 -->
              <el-form-item label="发货地区" prop="location" required>
                <el-cascader
                  v-model="auctionForm.location"
                  :options="regions"
                  placeholder="请选择发货地区"
                  style="width: 100%;"
                />
              </el-form-item>
            </el-form>
          </div>
        </section>

        <!-- 确认发布 -->
        <section v-show="currentStep === 3" class="form-section">
          <div class="section-header">
            <h2 class="section-title">
              <el-icon><Check /></el-icon>
              确认发布信息
            </h2>
            <div class="section-subtitle">确认信息无误后发布您的商品</div>
          </div>

          <div class="preview-container">
            <!-- 商品预览 -->
            <div class="preview-card">
              <div class="preview-images">
                <el-carousel v-if="imageForm.images.length > 0" height="300px">
                  <el-carousel-item
                    v-for="(image, index) in imageForm.images"
                    :key="index"
                  >
                    <el-image
                      :src="image"
                      fit="cover"
                      class="preview-image"
                    />
                  </el-carousel-item>
                </el-carousel>
                <div v-else class="no-images">

                  <img src="https://dsfs.oppo.com/archives/201806/201806050706115b1679a702ee6.jpg" alt="默认图片" style="width: 300px; height: auto; display: block; margin: 0 auto;"/>
                </div>
              </div>

              <div class="preview-content">
                <h3 class="preview-title">{{ basicForm.title }}</h3>
                <div class="preview-category">
                  <el-tag>{{ selectedCategory?.name }}</el-tag>
                </div>
                <div class="preview-condition">
                  <span>商品状态：</span>
                  <span class="condition-text">{{ conditionText }}</span>
                </div>
                <div class="preview-description">
                  <p>{{ basicForm.description }}</p>
                </div>

                <div class="preview-price">
                  <div class="price-item">
                    <span class="price-label">起拍价：</span>
                    <span class="price-value">¥{{ auctionForm.startingPrice }}</span>
                  </div>
                  <div v-if="auctionForm.reservePrice" class="price-item">
                    <span class="price-label">保留价：</span>
                    <span class="price-value">¥{{ auctionForm.reservePrice }}</span>
                  </div>
                </div>

                <div class="preview-time">
                  <div class="time-item">
                    <el-icon><Calendar /></el-icon>
                    <span>开始时间：{{ formatTime(auctionForm.startTime) }}</span>
                  </div>
                  <div class="time-item">
                    <el-icon><Clock /></el-icon>
                    <span>结束时间：{{ formatTime(auctionForm.endTime) }}</span>
                  </div>
                </div>

                <div class="preview-shipping">
                  <el-icon><Truck /></el-icon>
                  <span>运费：{{ shippingText }}</span>
                </div>

                <div class="preview-location">
                  <el-icon><Location /></el-icon>
                  <span>发货地区：{{ locationText }}</span>
                </div>
              </div>
            </div>

            <!-- 发布协议 -->
            <div class="agreement">
              <el-checkbox v-model="agreed" size="large">
                我已阅读并同意
                <el-link type="primary" href="/agreement" target="_blank">
                  《拍卖平台用户协议》
                </el-link>
                和
                <el-link type="primary" href="/privacy" target="_blank">
                  《隐私政策》
                </el-link>
              </el-checkbox>
            </div>

            <!-- 发布提示 -->
            <div class="publish-tips">
              <div class="tip-item warning">
                <el-icon><Warning /></el-icon>
                <span>发布后商品信息将无法修改，请仔细核对</span>
              </div>
              <div class="tip-item info">
                <el-icon><InfoFilled /></el-icon>
                <span>发布后商品将进入审核状态，审核通过后即可开始拍卖</span>
              </div>
            </div>
          </div>
        </section>

        <!-- 按钮区域 -->
        <div class="form-actions">
          <el-button
            v-if="currentStep > 0"
            @click="prevStep"
            class="prev-btn"
          >
            <el-icon><ArrowLeft /></el-icon>
            上一步
          </el-button>

          <el-button
            v-if="currentStep < steps.length - 1"
            type="primary"
            @click="nextStep"
            class="next-btn"
          >
            下一步
            <el-icon><ArrowRight /></el-icon>
          </el-button>

          <el-button
            v-if="currentStep === steps.length - 1"
            type="success"
            :loading="submitting"
            :disabled="!agreed"
            @click="submitItem"
            class="submit-btn"
          >
            <el-icon><Upload /></el-icon>
            确认发布
          </el-button>

          <el-button
            v-if="currentStep < steps.length - 1"
            @click="saveDraft"
            class="draft-btn"
          >
            保存草稿
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
// 组件卸载时清理
import {computed, onMounted, onUnmounted, reactive, ref} from 'vue'
import {useRouter} from 'vue-router'
import {ElMessage, type FormInstance} from 'element-plus'
import {
  ArrowLeft,
  ArrowRight,
  Calendar,
  Check,
  Clock,
  Document,
  InfoFilled,
  Location,
  Picture,
  PriceTag,
  Upload,
  Warning
} from '@element-plus/icons-vue'
import {useAuthStore} from '@/stores/auth'
import {useItemStore} from '@/stores/item'
import ImageUploader from '@/components/ImageUploader.vue'
import CategorySelector from '@/components/CategorySelector.vue'
import AuctionTimePicker from '@/components/AuctionTimePicker.vue'
import dayjs from 'dayjs'

const router = useRouter()
const authStore = useAuthStore()
const itemStore = useItemStore()

// 步骤定义
const steps = [
  { key: 'basic', label: '基本信息' },
  { key: 'images', label: '上传图片' },
  { key: 'auction', label: '拍卖设置' },
  { key: 'confirm', label: '确认发布' }
]

const currentStep = ref(0)
const submitting = ref(false)
const agreed = ref(false)

// 表单引用
const basicFormRef = ref<FormInstance>()
const auctionFormRef = ref<FormInstance>()
const imageUploaderRef = ref()

// 表单数据
const basicForm = reactive({
  title: '',
  description: '',
  categoryId: '',
  condition: 'good',
  brand: '',
  model: '',
  tags: []
})

const imageForm = reactive({
  images: []
})

const auctionForm = reactive({
  startingPrice: 100,
  reservePrice: null as number | null,
  bidIncrement: 100,
  startTime: new Date(),
  endTime: '',
  shippingOption: 'buyer',
  shippingCost: 0,
  location: []
})

// 其他数据
const popularTags = ref(['热门', '新品', '限时', '二手', '正品', '包邮', '特价'])
const selectedCategory = ref<any>(null)

// 加价幅度选项
const bidIncrements = [
  { value: 10, label: '10元' },
  { value: 50, label: '50元' },
  { value: 100, label: '100元' },
  { value: 200, label: '200元' },
  { value: 500, label: '500元' }
]

// 地区数据
const regions = [
  {
    value: 'beijing',
    label: '北京',
    children: [
      { value: 'dongcheng', label: '东城区' },
      { value: 'xicheng', label: '西城区' },
      { value: 'chaoyang', label: '朝阳区' }
    ]
  },
  {
    value: 'shanghai',
    label: '上海',
    children: [
      { value: 'huangpu', label: '黄浦区' },
      { value: 'xuhui', label: '徐汇区' },
      { value: 'pudong', label: '浦东新区' }
    ]
  }
  // 更多地区...
]

// 验证规则
const basicRules = {
  title: [
    { required: true, message: '请输入商品标题', trigger: 'blur' },
    { min: 2, max: 60, message: '标题长度在2到60个字符', trigger: 'blur' }
  ],
  description: [
    { required: true, message: '请输入商品描述', trigger: 'blur' },
    { min: 0, max: 2000, message: '描述长度在0到2000个字符', trigger: 'blur' }
  ],
  categoryId: [
    { required: true, message: '请选择商品分类', trigger: 'change' }
  ],
  condition: [
    { required: true, message: '请选择商品状态', trigger: 'change' }
  ]
}

const auctionRules = {
  startingPrice: [
    { required: true, message: '请输入起拍价', trigger: 'blur' },
    { type: 'number', min: 1, message: '起拍价不能低于1元', trigger: 'blur' }
  ],
  bidIncrement: [
    { required: true, message: '请选择加价幅度', trigger: 'change' }
  ],
  endTime: [
    { required: true, message: '请设置拍卖结束时间', trigger: 'change' }
  ],
  shippingCost: [
    { type: 'number', min: 0, max: 500, message: '运费金额在0到500元之间', trigger: 'blur' }
  ],
  location: [
    { required: true, message: '请选择发货地区', trigger: 'change' }
  ]
}

// 计算属性
const progressStyle = computed(() => ({
  width: `${(currentStep.value / (steps.length - 1)) * 100}%`
}))

const conditionText = computed(() => {
  const map: Record<string, string> = {
    new: '全新',
    like_new: '几乎全新',
    good: '良好',
    fair: '一般',
    poor: '较差'
  }
  return map[basicForm.condition] || '未知'
})

const shippingText = computed(() => {
  switch (auctionForm.shippingOption) {
    case 'free': return '卖家包邮'
    case 'buyer': return '买家承担运费'
    case 'specific': return `¥${auctionForm.shippingCost}`
    default: return '未知'
  }
})

const locationText = computed(() => {
  if (auctionForm.location.length === 0) return '未设置'
  return auctionForm.location.join(' - ')
})

// 方法
const goToStep = (index: number) => {
  if (index < currentStep.value) {
    currentStep.value = index
  }
}

const validateCurrentStep = async (): Promise<boolean> => {
  switch (currentStep.value) {
    case 0:
      if (!basicFormRef.value) return false
      try {
        await basicFormRef.value.validate()
        return true
      } catch (error) {
        return false
      }
    case 1:
      if (imageForm.images.length === 0) {
        ElMessage.warning('上传成功')
        return true
      }
      return true
    case 2:
      if (!auctionFormRef.value) return false
      try {
        await auctionFormRef.value.validate()
        return true
      } catch (error) {
        return false
      }
    default:
      return true
  }
}

const nextStep = async () => {
  const isValid = await validateCurrentStep()
  if (isValid && currentStep.value < steps.length - 1) {
    currentStep.value++
  }
}

const prevStep = () => {
  if (currentStep.value > 0) {
    currentStep.value--
  }
}

const handleCategoryChange = (category: any) => {
  selectedCategory.value = category
}

const handleImagesChange = (files: File[]) => {
  console.log('图片已更新:', files.length)
}

const handleTimeChange = (endTime: Date, duration: number) => {
  console.log('拍卖时间设置:', { endTime, duration })
}

const formatTime = (time: string | Date) => {
  return dayjs(time).format('YYYY-MM-DD HH:mm')
}

const saveDraft = async () => {
  const draft = {
    basic: { ...basicForm },
    images: [...imageForm.images],
    auction: { ...auctionForm }
  }

  try {
    localStorage.setItem('item_draft', JSON.stringify(draft))
    ElMessage.success('草稿保存成功')
  } catch (error) {
    ElMessage.error('草稿保存失败')
  }
}

const loadDraft = () => {
  try {
    const draftStr = localStorage.getItem('item_draft')
    if (draftStr) {
      const draft = JSON.parse(draftStr)
      Object.assign(basicForm, draft.basic)
      imageForm.images = draft.images
      Object.assign(auctionForm, draft.auction)
    }
  } catch (error) {
    console.warn('加载草稿失败:', error)
  }
}

const submitItem = async () => {
  if (!agreed.value) {
    ElMessage.warning('请先同意用户协议')
    return
  }

  // 验证所有步骤
  for (let i = 0; i < steps.length - 1; i++) {
    currentStep.value = i
    await new Promise(resolve => setTimeout(resolve, 100))
    const isValid = await validateCurrentStep()
    if (!isValid) {
      ElMessage.warning(`请完善第${i + 1}步的信息`)
      return
    }
  }

  currentStep.value = steps.length - 1

  submitting.value = true
  try {
    // 构建提交数据
    const itemData = {
      title: basicForm.title,
      description: basicForm.description,
      category: basicForm.categoryId,
      condition: basicForm.condition,
      brand: basicForm.brand,
      model: basicForm.model,
      tags: basicForm.tags,
      images: imageForm.images,
      starting_price: auctionForm.startingPrice,
      reserve_price: auctionForm.reservePrice,
      bid_increment: auctionForm.bidIncrement,
      end_time: auctionForm.endTime,
      shipping_option: auctionForm.shippingOption,
      shipping_cost: auctionForm.shippingCost,
      location: auctionForm.location.join('/')
    }

    // 调用API
    const response = await itemStore.createItem(itemData)

    if (response.success) {
      ElMessage.success('商品发布成功！')

      // 清除草稿
      localStorage.removeItem('item_draft')

      // 跳转到商品详情页
      router.push(`/item-published/${response.data.id}`)
    } else {
      ElMessage.error(response.message || '发布失败，请重试')
    }
  } catch (error) {
    console.error('发布商品失败:', error)
    ElMessage.error('发布失败，请稍后重试')
  } finally {
    submitting.value = false
  }
}

// 离开页面提示
const beforeUnloadHandler = (e: BeforeUnloadEvent) => {
  const hasDraft = localStorage.getItem('item_draft')
  if (hasDraft) {
    e.preventDefault()
    e.returnValue = '您有未保存的草稿，确定要离开吗？'
  }
}

onMounted(() => {
  // 加载草稿
  loadDraft()

  // 检查登录状态
  if (!authStore.isAuthenticated) {
    ElMessage.warning('请先登录后再发布商品')
    router.push('/login')
    return
  }

  // 设置拍卖开始时间为当前时间
  auctionForm.startTime = new Date()
  auctionForm.endTime = dayjs().add(1, 'day').toISOString()

  // 添加页面离开提示
  window.addEventListener('beforeunload', beforeUnloadHandler)
})

onUnmounted(() => {
  window.removeEventListener('beforeunload', beforeUnloadHandler)
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.create-item-page {
  min-height: 100vh;
  background: var(--color-bg-secondary);
  padding-bottom: var(--spacing-4xl);
}

.progress-bar {
  background: var(--bg-primary);
  box-shadow: var(--shadow-md);
  padding: var(--spacing-xl) 0;
  position: sticky;
  top: 0;
  z-index: 100;
}

.progress-steps {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 var(--spacing-lg);
  display: flex;
  justify-content: space-between;
  position: relative;
}

.progress-line {
  position: absolute;
  top: 24px;
  left: 10%;
  width: 80%;
  height: 3px;
  background: var(--color-primary);
  z-index: 1;
  transition: width 0.3s ease;
}

.step-item {
  position: relative;
  z-index: 2;
  display: flex;
  flex-direction: column;
  align-items: center;
  cursor: pointer;
  min-width: 100px;

  &.active {
    .step-icon {
      background: var(--color-primary);
      color: white;
      border-color: var(--color-primary);
    }

    .step-label {
      color: var(--color-primary);
      font-weight: var(--font-weight-semibold);
    }
  }

  &.completed {
    .step-icon {
      background: var(--color-success);
      color: white;
      border-color: var(--color-success);
    }

    .step-label {
      color: var(--color-success);
    }
  }
}

.step-icon {
  width: 48px;
  height: 48px;
  border: 3px solid var(--el-border-color);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: var(--font-weight-bold);
  background: white;
  transition: all var(--transition-base);
  margin-bottom: var(--spacing-sm);
}

.step-label {
  font-size: var(--font-size-sm);
  color: var(--el-text-color-secondary);
  transition: color var(--transition-base);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--spacing-3xl) var(--spacing-lg);
}

.form-container {
  background: var(--bg-primary);
  border-radius: var(--border-radius-2xl);
  box-shadow: var(--shadow-xl);
  overflow: hidden;
}

.form-section {
  padding: var(--spacing-3xl);
  animation: fadeIn 0.3s ease;

  @include responsive(xs) {
    padding: var(--spacing-xl);
  }
}

.section-header {
  margin-bottom: var(--spacing-3xl);
  text-align: center;
}

.section-title {
  font-size: var(--font-size-3xl);
  font-weight: var(--font-weight-bold);
  color: var(--color-text-primary);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-md);
}

.section-subtitle {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  max-width: 600px;
  margin: 0 auto;
}

.form-content {
  max-width: 800px;
  margin: 0 auto;
}

.basic-form,
.auction-form {
  .el-form-item {
    margin-bottom: var(--spacing-xl);
  }
}

.form-hint {
  font-size: var(--font-size-xs);
  color: var(--el-text-color-secondary);
  margin-top: 4px;
}

.upload-tips {
  margin-top: var(--spacing-xl);
  padding: var(--spacing-lg);
  background: var(--el-color-info-light-9);
  border-radius: var(--border-radius-lg);
  border-left: 4px solid var(--el-color-info);
}

.tip-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-sm);

  &:last-child {
    margin-bottom: 0;
  }

  .el-icon {
    flex-shrink: 0;
  }

  span {
    font-size: var(--font-size-sm);
    color: var(--el-text-color-secondary);
  }
}

.preview-container {
  max-width: 800px;
  margin: 0 auto;
}

.preview-card {
  background: white;
  border-radius: var(--border-radius-xl);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
  margin-bottom: var(--spacing-xl);
}

.preview-images {
  height: 300px;
  background: var(--color-bg-secondary);

  .no-images {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: var(--el-text-color-placeholder);

    .el-icon {
      font-size: 48px;
      margin-bottom: var(--spacing-sm);
    }
  }
}

.preview-content {
  padding: var(--spacing-xl);
}

.preview-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--color-text-primary);
  margin-bottom: var(--spacing-md);
}

.preview-category {
  margin-bottom: var(--spacing-md);
}

.preview-condition {
  margin-bottom: var(--spacing-lg);

  .condition-text {
    font-weight: var(--font-weight-semibold);
    color: var(--color-primary);
  }
}

.preview-description {
  margin-bottom: var(--spacing-xl);
  padding: var(--spacing-lg);
  background: var(--color-bg-secondary);
  border-radius: var(--border-radius-lg);
  font-size: var(--font-size-sm);
  line-height: 1.6;
  color: var(--el-text-color-regular);
}

.preview-price {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-xl);
}

.price-item {
  padding: var(--spacing-md);
  background: var(--el-color-primary-light-9);
  border-radius: var(--border-radius-lg);
  border: 1px solid var(--el-color-primary-light-5);
}

.price-label {
  font-size: var(--font-size-sm);
  color: var(--el-text-color-secondary);
  display: block;
  margin-bottom: 4px;
}

.price-value {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-bold);
  color: var(--color-primary);
}

.preview-time,
.preview-shipping,
.preview-location {
  display: flex;
  align-items: center;
  gap: var(--spacing-sm);
  margin-bottom: var(--spacing-md);
  padding: var(--spacing-sm) 0;
  border-bottom: 1px solid var(--el-border-color);

  &:last-child {
    border-bottom: none;
    margin-bottom: 0;
  }

  .el-icon {
    color: var(--el-text-color-secondary);
  }

  span {
    font-size: var(--font-size-sm);
    color: var(--el-text-color-regular);
  }
}

.agreement {
  margin-bottom: var(--spacing-xl);
  padding: var(--spacing-lg);
  background: var(--color-bg-secondary);
  border-radius: var(--border-radius-lg);
  text-align: center;
}

.publish-tips {
  .tip-item {
    padding: var(--spacing-md);
    border-radius: var(--border-radius-lg);
    margin-bottom: var(--spacing-md);

    &.warning {
      background: var(--el-color-warning-light-9);
      border-left: 4px solid var(--el-color-warning);

      .el-icon {
        color: var(--el-color-warning);
      }
    }

    &.info {
      background: var(--el-color-info-light-9);
      border-left: 4px solid var(--el-color-info);

      .el-icon {
        color: var(--el-color-info);
      }
    }
  }
}

.form-actions {
  display: flex;
  justify-content: center;
  gap: var(--spacing-lg);
  padding: var(--spacing-3xl);
  border-top: 1px solid var(--el-border-color);
  background: var(--color-bg-secondary);

  @include responsive(xs) {
    flex-direction: column;
    gap: var(--spacing-md);
  }
}

.prev-btn,
.next-btn,
.submit-btn,
.draft-btn {
  min-width: 120px;
  height: 48px;
  font-weight: var(--font-weight-semibold);

  @include responsive(xs) {
    width: 100%;
  }
}

.submit-btn {
  background: var(--color-success);
  border-color: var(--color-success);

  &:hover {
    background: var(--color-success-dark);
    border-color: var(--color-success-dark);
  }
}

.draft-btn {
  color: var(--el-text-color-secondary);
  border-color: var(--el-border-color);

  &:hover {
    color: var(--color-primary);
    border-color: var(--color-primary);
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>