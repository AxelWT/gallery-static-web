// ================================
// 照片数据配置
// ================================
// 数据由 gen_photos.py 自动生成，或手动在此数组中添加
// 格式: { src: '照片路径', category: '分类名', name: '显示名称' }

// 如果 photos_data.js 存在，会被自动加载
var photos = typeof photosData !== 'undefined' ? photosData : [];

// ================================
// 初始化
// ================================

// 从 localStorage 加载用户保存的数据
function loadPhotosData() {
  const saved = localStorage.getItem('photoGalleryData');
  if (saved) {
    try {
      return JSON.parse(saved);
    } catch (e) {
      console.warn('Failed to parse saved data');
    }
  }
  return photos;
}

// 获取分类列表
function getCategories(photoList) {
  const categories = new Set(photoList.map(p => p.category).filter(Boolean));
  // 过滤掉"全部"，避免与 all 冲突
  categories.delete('全部');
  return ['all', ...Array.from(categories).sort()];
}

// 渲染筛选标签
function renderFilterTags(categoryList, currentCategory = 'all') {
  const container = document.getElementById('filterTags');
  container.innerHTML = '';

  categoryList.forEach(cat => {
    const btn = document.createElement('button');
    btn.className = `filter-tag ${cat === currentCategory ? 'active' : ''}`;
    btn.dataset.category = cat;
    btn.textContent = cat === 'all' ? '全部' : cat;
    btn.addEventListener('click', () => filterPhotos(cat));
    container.appendChild(btn);
  });
}

// 渲染照片卡片
function renderPhotos(photoList) {
  const grid = document.getElementById('galleryGrid');
  const empty = document.getElementById('emptyState');

  grid.innerHTML = '';

  if (photoList.length === 0) {
    empty.style.display = 'block';
    return;
  }

  empty.style.display = 'none';

  photoList.forEach((photo, index) => {
    const card = document.createElement('div');
    card.className = 'photo-card';
    card.style.animationDelay = `${(index % 8) * 0.05}s`;
    card.innerHTML = `
      <img src="${photo.src}" alt="${photo.name || photo.category}" loading="lazy">
      ${photo.category ? `<span class="category-tag">${photo.category}</span>` : ''}
    `;

    card.addEventListener('click', () => openLightbox(index));
    grid.appendChild(card);
  });
}

// 筛选照片
function filterPhotos(category) {
  // 更新标签状态
  document.querySelectorAll('.filter-tag').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.category === category);
  });

  // 筛选显示
  const filtered = category === 'all'
    ? currentPhotos
    : currentPhotos.filter(p => p.category === category);

  renderPhotos(filtered);
  currentFiltered = filtered;
}

// ================================
// 灯箱功能
// ================================

let currentPhotos = [];
let currentFiltered = [];
let lightboxIndex = 0;

function openLightbox(index) {
  lightboxIndex = index;
  const photo = currentFiltered[index];
  if (!photo) return;

  const lightbox = document.getElementById('lightbox');
  const img = document.getElementById('lightboxImage');
  const caption = document.getElementById('lightboxCaption');

  img.src = photo.src;
  img.alt = photo.name || photo.category;
  caption.textContent = photo.name || photo.category;

  lightbox.classList.add('active');
  document.body.style.overflow = 'hidden';
}

function closeLightbox() {
  document.getElementById('lightbox').classList.remove('active');
  document.body.style.overflow = '';
}

function showPrev() {
  lightboxIndex = (lightboxIndex - 1 + currentFiltered.length) % currentFiltered.length;
  openLightbox(lightboxIndex);
}

function showNext() {
  lightboxIndex = (lightboxIndex + 1) % currentFiltered.length;
  openLightbox(lightboxIndex);
}

// ================================
// 事件监听
// ================================

document.getElementById('lightboxClose').addEventListener('click', closeLightbox);
document.getElementById('lightboxPrev').addEventListener('click', showPrev);
document.getElementById('lightboxNext').addEventListener('click', showNext);

document.getElementById('lightbox').addEventListener('click', (e) => {
  if (e.target.id === 'lightbox') closeLightbox();
});

document.addEventListener('keydown', (e) => {
  const lightbox = document.getElementById('lightbox');
  if (!lightbox.classList.contains('active')) return;

  if (e.key === 'Escape') closeLightbox();
  if (e.key === 'ArrowLeft') showPrev();
  if (e.key === 'ArrowRight') showNext();
});

// ================================
// 主题切换
// ================================

function initTheme() {
  const saved = localStorage.getItem('theme');
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

  if (saved === 'dark' || (!saved && prefersDark)) {
    document.documentElement.setAttribute('data-theme', 'dark');
  }
}

function toggleTheme() {
  const html = document.documentElement;
  const current = html.getAttribute('data-theme');
  const next = current === 'dark' ? 'light' : 'dark';

  html.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
}

document.getElementById('themeToggle').addEventListener('click', toggleTheme);

// 初始化主题
initTheme();

// ================================
// 初始化入口
// ================================

function init() {
  currentPhotos = loadPhotosData();

  if (currentPhotos.length === 0) {
    // 显示空状态提示
    document.getElementById('emptyState').style.display = 'block';
    return;
  }

  // 渲染
  const categories = getCategories(currentPhotos);
  renderFilterTags(categories);
  renderPhotos(currentPhotos);
  currentFiltered = currentPhotos;
}

// 启动
init();

// ================================
// 开发者工具: 生成数据
// ================================
// 在浏览器控制台运行以下代码可从页面图片生成数据:
//
// const imgs = document.querySelectorAll('.photo-card img');
// const data = Array.from(imgs).map(img => ({
//   src: img.src.split('/').pop(),
//   category: '未分类',
//   name: img.alt
// }));
// console.log(JSON.stringify(data, null, 2));