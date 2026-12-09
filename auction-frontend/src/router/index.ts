import { createRouter, createWebHistory, RouteRecordRaw, NavigationGuardNext, RouteLocationNormalized } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import AuctionList from '@/components/AuctionList.vue'
import ItemPublished from '@/views/ItemPublished.vue'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Login',
    component: () => import('@/views/auth/Login.vue'),
    meta: { title: '登录', transition: 'scale' },
  },
  {
    path: '/home',
    name: 'Home',
    component: () => import('@/views/Home.vue'),
    meta: { title: '首页', transition: 'fade' },
  },
  {
    path: '/login',
    name: 'LoginRedirect',
    redirect: '/',
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/auth/Register.vue'),
    meta: { title: '注册', transition: 'scale' },
  },
  {
    path: '/items',
    name: 'Items',
    component: () => import('@/views/Items.vue'),
    meta: { title: '拍卖品列表', transition: 'slide-left' },
  },
  {
    path: '/items/:id',
    name: 'ItemDetail',
    component: () => import('@/views/ItemDetail.vue'),
    meta: { title: '拍卖品详情', transition: 'slide-left' },
  },
  {
    path: '/items/create',
    name: 'CreateItem',
    component: () => import('@/views/CreateItem.vue'),
    meta: { title: '发布拍卖品', requiresAuth: true, transition: 'slide-up' },
  },

  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true, transition: 'slide-right' },
  },
  {
    path: '/my-items',
    name: 'MyItems',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '我的拍卖品', requiresAuth: true, transition: 'slide-right' },
  },
  {
    path: '/my-bids',
    name: 'MyBids',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '我的出价', requiresAuth: true, transition: 'slide-right' },
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面不存在', transition: 'fade' },
  },
  {
    path: '/auctions',
    name: 'Auctions',
    component: AuctionList
  },
  {
    path: '/item-published/:id?',
    name: 'ItemPublished',
    component: ItemPublished,
    props: true
  }
]

const router = createRouter({
  history: createWebHistory((import.meta as any).env.BASE_URL),
  routes,
})

router.beforeEach((to: RouteLocationNormalized, _from: RouteLocationNormalized, next: NavigationGuardNext) => {
  document.title = `${to.meta.title || '拍卖网站'} - 拍卖网站`

  const authStore = useAuthStore()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else {
    next()
  }
})


export default router
