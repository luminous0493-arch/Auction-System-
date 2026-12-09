<template>
  <div class="category-selector">
    <div class="selector-header">
      <label class="selector-label">
        <span class="required">*</span>
        商品分类
      </label>
      <el-button
        v-if="showManage"
        type="text"
        size="small"
        @click="showCategoryDialog = true"
      >
        管理分类
      </el-button>
    </div>

    <div class="category-grid">
      <div
        v-for="category in categories"
        :key="category.id"
        class="category-item"
        :class="{ active: selectedCategory === category.id }"
        @click="selectCategory(category.id)"
      >
        <div class="category-icon">
          <el-icon :size="24">
            <component :is="category.icon" />
          </el-icon>
        </div>
        <div class="category-info">
          <div class="category-name">{{ category.name }}</div>
          <div class="category-count">{{ category.itemCount }} 件商品</div>
        </div>
      </div>
    </div>

    <!-- 自定义分类输入 -->
    <div v-if="allowCustom" class="custom-category">
      <el-input
        v-model="customCategory"
        placeholder="输入其他分类名称"
        :prefix-icon="Plus"
        @keyup.enter="addCustomCategory"
      >
        <template #append>
          <el-button @click="addCustomCategory">添加</el-button>
        </template>
      </el-input>
    </div>

    <!-- 分类管理对话框 -->
    <el-dialog
      v-model="showCategoryDialog"
      title="管理分类"
      width="600px"
      :close-on-click-modal="false"
    >
      <category-manager @update="loadCategories" />
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import CategoryManager from './CategoryManager.vue'
import { ElMessage } from 'element-plus'

interface Category {
  id: string
  name: string
  icon: string
  itemCount: number
  parentId?: string
  children?: Category[]
}

const props = withDefaults(defineProps<{
  modelValue?: string
  categories?: Category[]
  allowCustom?: boolean
  showManage?: boolean
}>(), {
  modelValue: '',
  categories: () => [],
  allowCustom: false,
  showManage: false
})

const emit = defineEmits<{
  'update:modelValue': [value: string]
  'change': [category: Category]
}>()

const selectedCategory = ref(props.modelValue)
const customCategory = ref('')
const showCategoryDialog = ref(false)
const localCategories = ref<Category[]>([
  { id: 'electronics', name: '电子产品', icon: 'Goods', itemCount: 156 },
  { id: 'clothing', name: '服装配饰', icon: 'ShoppingCart', itemCount: 89 },
  { id: 'furniture', name: '家居用品', icon: 'OfficeBuilding', itemCount: 67 },
  { id: 'collectibles', name: '收藏品', icon: 'Trophy', itemCount: 42 },
  { id: 'books', name: '图书音像', icon: 'Notebook', itemCount: 34 },
  { id: 'sports', name: '运动户外', icon: 'Basketball', itemCount: 28 },
  { id: 'art', name: '艺术品', icon: 'Brush', itemCount: 19 },
  { id: 'other', name: '其他', icon: 'More', itemCount: 56 }
])

// 计算属性
const categories = computed(() => {
  return props.categories.length > 0 ? props.categories : localCategories.value
})

const selectCategory = (categoryId: string) => {
  selectedCategory.value = categoryId
  emit('update:modelValue', categoryId)

  const category = categories.value.find(c => c.id === categoryId)
  if (category) {
    emit('change', category)
  }
}

const addCustomCategory = () => {
  if (!customCategory.value.trim()) {
    ElMessage.warning('请输入分类名称')
    return
  }

  const newCategory = {
    id: `custom_${Date.now()}`,
    name: customCategory.value.trim(),
    icon: 'Star',
    itemCount: 0
  }

  localCategories.value.push(newCategory)
  selectCategory(newCategory.id)
  customCategory.value = ''
  ElMessage.success('自定义分类添加成功')
}

const loadCategories = async () => {
  // 这里可以加载服务器上的分类数据
  try {
    // const response = await fetchCategories()
    // localCategories.value = response.data
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

// 暴露方法
defineExpose({
  getSelectedCategory: () => categories.value.find(c => c.id === selectedCategory.value),
  clearSelection: () => {
    selectedCategory.value = ''
    emit('update:modelValue', '')
  }
})

onMounted(() => {
  loadCategories()
})
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';
.category-selector {
  width: 100%;
}

.selector-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--spacing-md);
}

.selector-label {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-semibold);
  color: var(--el-text-color-primary);

  .required {
    color: var(--color-error);
    margin-right: 4px;
  }
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: var(--spacing-md);
  margin-bottom: var(--spacing-lg);
}

.category-item {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
  padding: var(--spacing-md);
  border: 2px solid var(--el-border-color);
  border-radius: var(--border-radius-lg);
  cursor: pointer;
  transition: all var(--transition-base);
  background: var(--el-color-white);

  &:hover {
    border-color: var(--color-primary-light);
    transform: translateY(-2px);
    box-shadow: var(--shadow-sm);
  }

  &.active {
    border-color: var(--color-primary);
    background: var(--el-color-primary-light-9);

    .category-icon {
      background: var(--color-primary);
      color: white;
    }

    .category-name {
      color: var(--color-primary);
      font-weight: var(--font-weight-semibold);
    }
  }
}

.category-icon {
  width: 48px;
  height: 48px;
  background: var(--el-color-info-light-9);
  border-radius: var(--border-radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--el-color-info);
  transition: all var(--transition-base);
}

.category-info {
  flex: 1;
  min-width: 0;
}

.category-name {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--el-text-color-primary);
  margin-bottom: 2px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.category-count {
  font-size: var(--font-size-xs);
  color: var(--el-text-color-secondary);
}

.custom-category {
  margin-top: var(--spacing-lg);
}

@include responsive(xs) {
  .category-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@include responsive(sm) {
  .category-grid {
    grid-template-columns: repeat(3, 1fr);
  }
}

@include responsive(md) {
  .category-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
</style>