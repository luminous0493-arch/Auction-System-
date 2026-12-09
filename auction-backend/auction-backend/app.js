// 最简单的后端服务器代码
const express = require('express');
const cors = require('cors');
const app = express();

// 允许前端访问
app.use(cors({
  origin: 'http://localhost:5174', // 你的前端开发服务器地址
  credentials: true
}));
app.use(cors());
app.use(express.json());

// 辅助函数：生成未来几小时的ISO时间字符串
function getFutureTime(hours) {
  const future = new Date();
  future.setHours(future.getHours() + hours);
  return future.toISOString();
}

// 测试路由 - 看看后端是否工作
app.get('/api/health', (req, res) => {
  res.json({
    message: '后端运行成功！',
    timestamp: new Date().toISOString()
  });
});

// 模拟拍卖品数据
app.get('/api/auctions', (req, res) => {
  res.json([
    { id: 1, title: 'iPhone 13 Pro', price: 3500, bids: 12 },
    { id: 2, title: 'MacBook Air M2', price: 7500, bids: 8 },
    { id: 3, title: '索尼相机', price: 4200, bids: 15 }
  ]);
});

// 获取拍卖品列表（支持多种查询参数）
app.get('/api/items', (req, res) => {
  let { status, category, limit, sort, search, page, stat } = req.query;

  console.log('收到items请求，参数:', req.query);

  // 修正前端错误的参数名
  if (stat && stat.includes('=ending')) {
    status = 'ending';
  }

  // 模拟数据库数据
  const allItems = [
    // 活跃的拍卖品 - 正常结束时间
    { id: 1, title: 'iPhone 13 Pro', price: 3500, currentBid: 3800, status: 'active', category: 'electronics', image: '/images/iphone.jpg', bids: 12, endTime: '2026-01-25T14:00:00Z', seller: '张三', viewCount: 156 },
    { id: 2, title: 'MacBook Air M2', price: 7500, currentBid: 7800, status: 'active', category: 'electronics', image: '/images/macbook.jpg', bids: 8, endTime: '2026-01-26T10:00:00Z', seller: '李四', viewCount: 98 },

    // 即将结束的拍卖品 (24小时内结束)
    { id: 3, title: '索尼全画幅相机', price: 4200, currentBid: 4500, status: 'active', category: 'electronics', image: '/images/camera.jpg', bids: 15, endTime: getFutureTime(12), seller: '王五', viewCount: 203 },
    { id: 4, title: '游戏主机 PS5', price: 2800, currentBid: 3000, status: 'active', category: 'gaming', image: '/images/ps5.jpg', bids: 5, endTime: getFutureTime(6), seller: '赵六', viewCount: 87 },
    { id: 5, title: '限量版球鞋', price: 1200, currentBid: 1500, status: 'active', category: 'fashion', image: '/images/shoes.jpg', bids: 25, endTime: getFutureTime(18), seller: '钱七', viewCount: 312 },
    { id: 6, title: '复古手表', price: 1800, currentBid: 2000, status: 'active', category: 'fashion', image: '/images/watch.jpg', bids: 7, endTime: getFutureTime(3), seller: '孙八', viewCount: 76 },

    // 已结束的拍卖品
    { id: 7, title: '艺术品油画', price: 5600, currentBid: 6000, status: 'ended', category: 'art', image: '/images/painting.jpg', bids: 3, endTime: '2026-01-15T14:00:00Z', seller: '周九', viewCount: 45 },
    { id: 8, title: '设计师沙发', price: 3200, currentBid: 3500, status: 'ended', category: 'home', image: '/images/sofa.jpg', bids: 9, endTime: '2026-01-16T19:00:00Z', seller: '吴十', viewCount: 67 },

    // 更多即将结束的
    { id: 9, title: '无人机', price: 2200, currentBid: 2500, status: 'active', category: 'electronics', image: '/images/drone.jpg', bids: 18, endTime: getFutureTime(23), seller: '郑十一', viewCount: 134 },
    { id: 10, title: '单反相机镜头', price: 1800, currentBid: 2000, status: 'active', category: 'electronics', image: '/images/lens.jpg', bids: 11, endTime: getFutureTime(5), seller: '王十二', viewCount: 89 },
  ];

  let filteredItems = [...allItems];

  // 状态过滤
  if (status) {
    if (status === 'ending') {
      // 即将结束的：结束时间在24小时内的
      const now = new Date();
      const tomorrow = new Date(now.getTime() + 24 * 60 * 60 * 1000);
      filteredItems = filteredItems.filter(item => {
        const endTime = new Date(item.endTime);
        return item.status === 'active' && endTime > now && endTime <= tomorrow;
      });
    } else {
      filteredItems = filteredItems.filter(item => item.status === status);
    }
  }

  // 分类过滤
  if (category) {
    filteredItems = filteredItems.filter(item => item.category === category);
  }

  // 搜索过滤
  if (search) {
    const searchLower = search.toLowerCase();
    filteredItems = filteredItems.filter(item =>
      item.title.toLowerCase().includes(searchLower)
    );
  }

  // 排序
  if (sort) {
    if (sort === 'ending') {
      filteredItems.sort((a, b) => new Date(a.endTime) - new Date(b.endTime));
    } else if (sort === 'popular') {
      filteredItems.sort((a, b) => b.viewCount - a.viewCount);
    } else if (sort === 'price-low') {
      filteredItems.sort((a, b) => a.currentBid - b.currentBid);
    } else if (sort === 'price-high') {
      filteredItems.sort((a, b) => b.currentBid - a.currentBid);
    }
  }

  // 分页
  const pageSize = limit ? parseInt(limit) : 10;
  const currentPage = parseInt(page) || 1;
  const totalItems = filteredItems.length;
  const totalPages = Math.ceil(totalItems / pageSize);

  const paginatedItems = filteredItems.slice(
    (currentPage - 1) * pageSize,
    currentPage * pageSize
  );

  // 响应
  const response = {
    success: true,
    data: paginatedItems,
    pagination: {
      total: totalItems,
      page: currentPage,
      pageSize: pageSize,
      totalPages: totalPages
    }
  };

  console.log('返回数据数量:', paginatedItems.length);
  res.json(response);
});

// 获取单个拍卖品详情
app.get('/api/items/:id', (req, res) => {
  const { id } = req.params;

  const mockItems = [
    { id: 1, title: 'iPhone 13 Pro', description: '几乎全新，使用一年，功能完好', price: 3500, currentBid: 3800, status: 'active', category: 'electronics', image: '/images/iphone.jpg', bids: 12, endTime: '2026-01-25T14:00:00Z', seller: '张三', location: '北京' },
    { id: 2, title: 'MacBook Air M2', description: '2022款，配置16G内存/512G硬盘', price: 7500, currentBid: 7800, status: 'active', category: 'electronics', image: '/images/macbook.jpg', bids: 8, endTime: '2026-01-26T10:00:00Z', seller: '李四', location: '上海' }
  ];

  const item = mockItems.find(item => item.id === parseInt(id));

  if (item) {
    res.json({ success: true, data: item });
  } else {
    res.status(404).json({ success: false, message: '拍卖品不存在' });
  }
});

// 获取分类列表
app.get('/api/categories', (req, res) => {
  const categories = [
    { id: 1, name: '电子产品', value: 'electronics', count: 45 },
    { id: 2, name: '时尚服饰', value: 'fashion', count: 32 },
    { id: 3, name: '家居用品', value: 'home', count: 28 },
    { id: 4, name: '书籍音乐', value: 'media', count: 19 },
    { id: 5, name: '体育用品', value: 'sports', count: 23 },
    { id: 6, name: '收藏品', value: 'collectibles', count: 15 }
  ];

  res.json({ success: true, data: categories });
});

// 获取统计数据
app.get('/api/stats', (req, res) => {
  try {
    const mockStats = {
      auctions: 42,
      users: 156,
      bids: 893,
      online: 23,
      todayAuctions: 8,
      endingSoon: 5,
      totalValue: 125430,
      activeAuctions: 28,
      completedAuctions: 14,
      categories: {
        electronics: 18,
        fashion: 12,
        home: 6,
        art: 4,
        gaming: 2
      }
    };

    console.log('返回统计数据');
    res.json({
      success: true,
      data: mockStats
    });
  } catch (error) {
    console.error('统计数据处理错误:', error);
    res.status(500).json({
      success: false,
      message: '获取统计数据失败'
    });
  }
});
app.get('/api/stats', (req, res) => {
  res.json({
    success: true,
    data: {
      auctions: 42,
      users: 156,
      bids: 893,
      online: 23,
      todayAuctions: 8,
      endingSoon: 5,
      totalValue: 125430,
      activeAuctions: 28,
      completedAuctions: 14
    }
  })
})
// 用户认证相关（占位）
app.post('/api/auth/login', (req, res) => {
  res.json({
    success: true,
    data: {
      token: 'mock-jwt-token-123456',
      user: { id: 1, name: '测试用户', email: 'test@example.com' }
    }
  });
});

app.post('/api/auth/register', (req, res) => {
  res.json({ success: true, message: '注册成功' });
});

app.get('/api/auth/user', (req, res) => {
  res.json({
    success: true,
    data: {
      id: 1,
      name: '测试用户',
      email: 'test@example.com',
      balance: 5000.00,
      avatar: '/images/avatar.jpg'
    }
  });
});

// 出价相关（占位）
app.post('/api/bids', (req, res) => {
  const { itemId, amount } = req.body;

  res.json({
    success: true,
    message: '出价成功',
    data: {
      id: Date.now(),
      itemId,
      amount,
      userId: 1,
      timestamp: new Date().toISOString()
    }
  });
});

app.get('/api/bids/user/:userId', (req, res) => {
  res.json({
    success: true,
    data: [
      { id: 1, itemTitle: 'iPhone 13 Pro', amount: 3800, status: 'winning', time: '2026-01-18T10:30:00Z' },
      { id: 2, itemTitle: 'MacBook Air', amount: 7800, status: 'outbid', time: '2026-01-18T09:15:00Z' }
    ]
  });
});

// 启动服务器
const PORT = 8000;
app.listen(PORT, () => {
  console.log('🎉 后端启动成功！');
  console.log(`📡 服务器地址: http://localhost:${PORT}`);
  console.log(`🔗 健康检查: http://localhost:${PORT}/api/health`);
  console.log(`📊 统计数据: http://localhost:${PORT}/api/stats`);
  console.log(`🛒 拍卖品列表: http://localhost:${PORT}/api/items?status=active&limit=4`);
  console.log(`⏰ 即将结束: http://localhost:${PORT}/api/items?status=ending&limit=4`);
});