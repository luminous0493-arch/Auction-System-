<template>
  <footer class="footer">
    <div class="container">
      <div class="footer-inner">
        <div class="footer-section">
          <h3>拍卖网站</h3>
          <p>安全、可靠的二手商品拍卖平台</p>
        </div>
        <div class="footer-section">
          <h4>快速链接</h4>
          <div class="footer-links">
            <router-link to="/home" class="footer-link">首页</router-link>
            <router-link to="/items" class="footer-link">拍卖品</router-link>
            <router-link to="/items/create" class="footer-link">发布拍卖</router-link>
          </div>
        </div>
        <div class="footer-section">
          <h4>帮助中心</h4>
          <div class="footer-links">
            <a href="#" class="footer-link">使用指南</a>
            <a href="#" class="footer-link">常见问题</a>
            <a href="#" class="footer-link">联系我们</a>
          </div>
        </div>
        <div class="footer-section">
          <h4>关于我们</h4>
          <div class="footer-links">
            <a href="#" class="footer-link">公司介绍</a>
            <a href="#" class="footer-link">服务条款</a>
            <a href="#" class="footer-link">隐私政策</a>
          </div>
        </div>
      </div>
      <div class="footer-bottom">
        <p>&copy; 2024 拍卖网站. 保留所有权利.</p>
      </div>
    </div>
  </footer>
</template>

<script setup lang="ts">
</script>

<style scoped lang="scss">
@import '@/styles/mixins.scss';

.footer {
  background: var(--bg-dark);
  color: var(--text-light);
  padding: var(--spacing-3xl) 0 var(--spacing-xl);
  margin-top: var(--spacing-3xl);
}

.footer-inner {
  display: flex;
  justify-content: space-between;
  gap: var(--spacing-xl);
  margin-bottom: var(--spacing-xl);
}

.footer-section {
  flex: 1;

  h3 {
    font-size: var(--font-size-xl);
    font-weight: 700;
    color: var(--text-white);
    margin-bottom: var(--spacing-sm);
  }

  h4 {
    font-size: var(--font-size-base);
    font-weight: 600;
    color: var(--text-white);
    margin-bottom: var(--spacing-md);
  }

  p {
    font-size: var(--font-size-sm);
    color: var(--text-light);
  }
}

.footer-links {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-sm);
}

.footer-link {
  color: var(--text-light);
  text-decoration: none;
  font-size: var(--font-size-sm);
  transition: color var(--transition-base);

  &:hover {
    color: var(--text-white);
  }
}

.footer-bottom {
  text-align: center;
  padding-top: var(--spacing-lg);
  border-top: 1px solid rgba(255, 255, 255, 0.1);

  p {
    font-size: var(--font-size-sm);
    color: var(--text-light);
  }
}

@include responsive(xs) {
  .footer-inner {
    flex-direction: column;
    gap: var(--spacing-lg);
  }

  .footer-links {
    align-items: center;
  }
}

@include responsive(sm) {
  .footer-inner {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .footer-section {
    flex: 1 1 200px;
  }

  .footer-links {
    align-items: flex-start;
  }
}
</style>
