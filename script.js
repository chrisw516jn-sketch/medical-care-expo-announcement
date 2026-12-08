let exhibitions = [];

async function loadData() {
  try {
    const response = await fetch('data.json');
    exhibitions = await response.json();
    renderExhibitions();
  } catch (error) {
    console.error('載入資料失敗:', error);
    document.getElementById('exhibitionList').innerHTML = '<p>無法載入展覽資料，請確認 data.json 存在。</p>';
  }
}

function renderExhibitions() {
  const search = document.getElementById('searchInput').value.toLowerCase();
  const category = document.getElementById('categoryFilter').value;
  const location = document.getElementById('locationFilter').value;
  const sort = document.getElementById('sortFilter').value;

  let filtered = exhibitions.filter(ex => {
    const matchSearch = !search || 
      ex.name.toLowerCase().includes(search) ||
      ex.venue.toLowerCase().includes(search) ||
      ex.description.toLowerCase().includes(search) ||
      ex.categories.some(c => c.includes(search));
    
    const matchCategory = !category || ex.categories.includes(category);
    const matchLocation = !location || ex.location === location;

    return matchSearch && matchCategory && matchLocation;
  });

  // Sort
  filtered.sort((a, b) => {
    if (sort === 'date-asc') return new Date(a.startDate) - new Date(b.startDate);
    if (sort === 'date-desc') return new Date(b.startDate) - new Date(a.startDate);
    if (sort === 'name') return a.name.localeCompare(b.name, 'zh-TW');
    return 0;
  });

  const container = document.getElementById('exhibitionList');
  
  if (filtered.length === 0) {
    container.innerHTML = '<p style="grid-column: 1/-1; text-align:center; padding:2rem; color:#64748b;">沒有符合條件的展覽</p>';
    return;
  }

  container.innerHTML = filtered.map(ex => `
    <article class="card">
      <div class="card-header">
        <h3>${ex.name}</h3>
      </div>
      <div class="card-body">
        <div class="meta">
          ${ex.categories.map(c => `<span class="badge">${c}</span>`).join('')}
          <span class="badge location">${ex.location}</span>
        </div>
        <div class="date">📅 ${ex.startDate} ～ ${ex.endDate}</div>
        <div class="venue">📍 ${ex.venue}</div>
        <div class="organizer">🏢 ${ex.organizer}</div>
        <div class="description">${ex.description}</div>
        <div class="source">來源：${ex.source}</div>
      </div>
      <div class="card-footer">
        ${ex.link && ex.link !== '#' ? `<a href="${ex.link}" target="_blank" class="btn">查看詳情</a>` : ''}
      </div>
    </article>
  `).join('');
}

// Event listeners
document.getElementById('searchInput').addEventListener('input', renderExhibitions);
document.getElementById('categoryFilter').addEventListener('change', renderExhibitions);
document.getElementById('locationFilter').addEventListener('change', renderExhibitions);
document.getElementById('sortFilter').addEventListener('change', renderExhibitions);

// Load on start
loadData();
