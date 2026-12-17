<template>
  <div class="page">
    <h1 class="page-title">我的记账本</h1>

    <!-- 1. 顶部 3 张收支统计卡片 -->
    <div class="summary-grid">
      <div class="card stat">
        <span class="label">总收入</span>
        <strong class="money income">+{{ totalIncome.toFixed(2) }} 元</strong>
      </div>
      <div class="card stat">
        <span class="label">总支出</span>
        <strong class="money expense">-{{ totalExpense.toFixed(2) }} 元</strong>
      </div>
      <div class="card stat">
        <span class="label">结余</span>
        <strong class="money balance">{{ balance.toFixed(2) }} 元</strong>
      </div>
    </div>

    <!-- 2. 记一笔表单 -->
    <div class="card form-bar">
      <input v-model="newTitle" placeholder="名称（如：奶茶）" />
      <input v-model="newAmount" type="number" placeholder="金额" />
      <select v-model="newType">
        <option value="expense">支出</option>
        <option value="income">收入</option>
      </select>
      <input v-model="newCategory" placeholder="分类（如：餐饮）" />
      <button class="btn-primary" @click="add">记一笔</button>
    </div>

    <!-- 3. 筛选栏 -->
    <div class="filter-bar">
      <span>账单明细（共 {{ filteredRecords.length }} 笔）</span>
      <select v-model="filterType">
        <option value="all">全部账单</option>
        <option value="income">只看收入</option>
        <option value="expense">只看支出</option>
      </select>
    </div>

    <!-- 4. 账单列表（注意改成循环 filteredRecords） -->
    <p v-if="filteredRecords.length === 0" class="empty">暂无账单记录，快记一笔吧！</p>

    <ul v-else class="record-list">
      <li v-for="item in filteredRecords" :key="item.id" class="card record-item">
        <!-- 编辑状态 -->
        <div v-if="editingId === item.id" class="edit-row">
          <input v-model="editTitle" placeholder="名称" />
          <input v-model="editAmount" type="number" placeholder="金额" />
          <select v-model="editType">
            <option value="expense">支出</option>
            <option value="income">收入</option>
          </select>
          <input v-model="editCategory" placeholder="分类" />
          <button class="btn-primary" @click="saveEdit(item.id)">保存</button>
          <button class="btn-gray" @click="editingId = null">取消</button>
        </div>

        <!-- 展示状态 -->
        <div v-else class="view-row">
          <div class="info">
            <span class="tag">{{ item.category }}</span>
            <span class="name">{{ item.title }}</span>
          </div>
          <div class="right">
            <!-- :class="item.type" 会自动变成 class="amount income"（绿色）或 class="amount expense"（红色） -->
            <span class="amount" :class="item.type">
              {{ item.type === 'income' ? '+' : '-' }}{{ item.amount }} 元
            </span>
            <button class="btn-gray" @click="startEdit(item)">编辑</button>
            <button class="btn-danger" @click="remove(item.id)">删除</button>
          </div>
        </div>
      </li>
    </ul>
  </div>
</template>


<script setup>
import { ref,computed,onMounted } from 'vue'
import axios from 'axios'

// 先用 3 条假数据练前端语法，第 4 关再换成从后端拿
const records = ref([])

// ← 新增：存输入框里的文字，一开始是空字符串
const newTitle = ref('')
const newAmount = ref('')
const newType = ref('expense') 
const newCategory = ref('餐饮') 
const editingId = ref(null)
const editTitle = ref('')
const editAmount = ref('')
const editType = ref('expense')
const editCategory = ref('')

// 筛选条件：'all' 全部 | 'income' 收入 | 'expense' 支出
const filterType = ref('all')

// ← 新增：点按钮时运行的函数
async function add() {
    // 如果没填名称，或者没填金额，就弹窗提醒并结束
  if (!newTitle.value || !newAmount.value) {
    alert('请先填写名称和金额')
    return
  }
  await axios.post('http://127.0.0.1:8000/records', {
    title: newTitle.value,
    amount: Number(newAmount.value),
    type: newType.value,
    category: newCategory.value,
  })
  newTitle.value = ''  // 添加完把输入框清空
  newAmount.value= ''


  await loadRecords()//保存完后，重新向后端要一次最新列表
}

// 删除一条账单
async function remove(id) {
  if (!confirm('确定要删除这条账单吗？')) return
  await axios.delete(`http://127.0.0.1:8000/records/${id}`)
  await loadRecords()
}
// 点击“编辑”：进入编辑状态，并把原来这条账单的内容填进输入框
function startEdit(item) {
  editingId.value = item.id
  editTitle.value = item.title
  editAmount.value = item.amount
  editType.value = item.type
  editCategory.value = item.category
}

// 点击“保存”：发 PUT 请求给后端，并退出编辑状态
async function saveEdit(id) {
  if (!editTitle.value || !editAmount.value) {
    alert('名称和金额不能为空')
    return
  }
  await axios.put(`http://127.0.0.1:8000/records/${id}`, {
    title: editTitle.value,
    amount: Number(editAmount.value),
    type: editType.value,
    category: editCategory.value,
  })
  editingId.value = null   // 退出编辑状态，变回普通文字
  await loadRecords()      // 重新拉取最新列表
}

// 向后端 GET /records 要所有账单
async function loadRecords() {
  const res = await axios.get('http://127.0.0.1:8000/records')
  records.value = res.data   // 后端返回的列表就在 res.data 里
}

// 自动计算总收入（records 一变，这里自动重算）
const totalIncome = computed(() => {
  let sum = 0
  for (const item of records.value) {
    if (item.type === 'income') {
      sum += item.amount
    }
  }
  return sum
})

// 自动计算总支出
const totalExpense = computed(() => {
  let sum = 0
  for (const item of records.value) {
    if (item.type === 'expense') {
      sum += item.amount
    }
  }
  return sum
})

const filteredRecords = computed(() => {
  if (filterType.value === 'all') return records.value
  return records.value.filter((item) => item.type === filterType.value)
})

// 自动计算结余（收入 - 支出）
const balance = computed(() => totalIncome.value - totalExpense.value)



// 网页刚打开时，自动执行一次 loadRecords
onMounted(() => {
  loadRecords()
})

</script>

<style scoped>
.page {
  max-width: 780px;
  margin: 36px auto;
  padding: 0 16px;
}

.page-title {
  text-align: center;
  margin: 0 0 24px;
  font-size: 28px;
}

.card {
  background: #ffffff;
  border-radius: 12px;
  padding: 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

/* 顶部 3 张卡片横向平均排列 */
.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}

.stat {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.label {
  font-size: 13px;
  color: #6b7280;
}

.money {
  font-size: 22px;
}

.income { color: #16a34a; }   /* 收入绿色 */
.expense { color: #dc2626; }  /* 支出红色 */
.balance { color: #2563eb; }  /* 结余蓝色 */

/* 新增表单栏 */
.form-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 20px;
}

input, select {
  padding: 8px 10px;
  border: 1px solid #d1d5db;
  border-radius: 8px;
  font-size: 14px;
  flex: 1;
  min-width: 110px;
}

button {
  padding: 8px 14px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  color: #ffffff;
  cursor: pointer;
}

button:hover { opacity: 0.9; }
.btn-primary { background: #2563eb; }
.btn-gray { background: #6b7280; }
.btn-danger { background: #ef4444; }

/* 筛选栏 */
.filter-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
  font-size: 14px;
  color: #4b5563;
}

.filter-bar select {
  flex: none;
  width: 130px;
}

/* 账单列表 */
.record-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.view-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.info, .right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.tag {
  background: #eff6ff;
  color: #2563eb;
  font-size: 12px;
  padding: 3px 8px;
  border-radius: 999px;
}

.name {
  font-weight: 600;
}

.amount {
  font-weight: 700;
  margin-right: 6px;
}

.edit-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.empty {
  text-align: center;
  color: #9ca3af;
  padding: 40px 0;
}
</style>