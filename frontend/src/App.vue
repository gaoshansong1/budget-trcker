<template>
  <div class="page">
    <!-- 1. 顶部标题 + 月份筛选 -->
    <div class="header">
      <h1>我的记账本</h1>
      <el-date-picker
        v-model="selectedMonth"
        type="month"
        value-format="YYYY-MM"
        placeholder="查看全部月份"
        clearable
        @change="loadAll"
      />
    </div>

    <!-- 2. 三张统计卡片（直接使用 Element Plus 的布局和卡片组件） -->
    <el-row :gutter="16" class="section">
      <el-col :xs="24" :sm="8">
        <el-card shadow="hover">
          <div class="stat-label">总收入（{{ selectedMonth || '全部' }}）</div>
          <div class="stat-value income">+{{ totalIncome.toFixed(2) }} 元</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-card shadow="hover">
          <div class="stat-label">总支出（{{ selectedMonth || '全部' }}）</div>
          <div class="stat-value expense">-{{ totalExpense.toFixed(2) }} 元</div>
        </el-card>
      </el-col>
      <el-col :xs="24" :sm="8">
        <el-card shadow="hover">
          <div class="stat-label">结余（{{ selectedMonth || '全部' }}）</div>
          <div class="stat-value balance">{{ balance.toFixed(2) }} 元</div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 3. 两张 ECharts 图表：左图支出分类饼图，右图各月收支对比柱状图 -->
    <el-row :gutter="16" class="section">
      <el-col :xs="24" :md="12">
        <el-card shadow="never">
          <template #header>
            <span>支出分类占比（{{ selectedMonth || '全部' }}）</span>
          </template>
          <div ref="pieChartRef" class="chart-box"></div>
        </el-card>
      </el-col>
      <el-col :xs="24" :md="12">
        <el-card shadow="never">
          <template #header>
            <span>各月收支对比</span>
          </template>
          <div ref="barChartRef" class="chart-box"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 4. 记一笔表单卡片 -->
    <el-card shadow="never" class="section">
      <template #header>
        <span>记一笔</span>
      </template>
      <div class="form-row">
        <el-input v-model="newTitle" placeholder="名称（如：奶茶）" style="flex: 1.3; min-width: 140px" />
        <el-input-number
          v-model="newAmount"
          :min="0.01"
          :precision="2"
          :controls="false"
          placeholder="金额"
          style="width: 120px"
        />
        <el-select v-model="newType" style="width: 100px">
          <el-option label="支出" value="expense" />
          <el-option label="收入" value="income" />
        </el-select>
        <!-- allow-create + filterable：既能下拉选常用分类，也能自己输入新分类 -->
        <el-select
          v-model="newCategory"
          filterable
          allow-create
          default-first-option
          placeholder="分类"
          style="width: 120px"
        >
          <el-option v-for="c in categories" :key="c" :label="c" :value="c" />
        </el-select>
        <el-date-picker
          v-model="newDate"
          type="date"
          value-format="YYYY-MM-DD"
          placeholder="选择日期"
          :clearable="false"
          style="width: 150px"
        />
        <el-button type="primary" @click="add">记一笔</el-button>
      </div>
    </el-card>

    <!-- 5. 账单明细表格 -->
    <el-card shadow="never">
      <template #header>
        <div class="table-header">
          <span>账单明细（共 {{ filteredRecords.length }} 笔）</span>
          <el-radio-group v-model="filterType" size="small">
            <el-radio-button value="all">全部</el-radio-button>
            <el-radio-button value="income">收入</el-radio-button>
            <el-radio-button value="expense">支出</el-radio-button>
          </el-radio-group>
        </div>
      </template>

      <el-table :data="filteredRecords" stripe empty-text="暂无账单记录，快记一笔吧！">
        <el-table-column prop="record_date" label="日期" width="120" />
        <el-table-column label="分类" width="110">
          <template #default="{ row }">
            <el-tag size="small" :type="row.type === 'income' ? 'success' : 'primary'">
              {{ row.category }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="名称" min-width="140" />
        <el-table-column label="金额" width="140" align="right">
          <template #default="{ row }">
            <span class="table-amount" :class="row.type">
              {{ row.type === 'income' ? '+' : '-' }}{{ Number(row.amount).toFixed(2) }} 元
            </span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="130" align="center">
          <template #default="{ row }">
            <el-button link type="primary" @click="startEdit(row)">编辑</el-button>
            <el-button link type="danger" @click="remove(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 6. 编辑弹窗（Element Plus 自带遮罩与居中动画） -->
    <el-dialog v-model="editDialogVisible" title="编辑账单" width="440px">
      <el-form label-width="64px">
        <el-form-item label="名称">
          <el-input v-model="editTitle" />
        </el-form-item>
        <el-form-item label="金额">
          <el-input-number v-model="editAmount" :min="0.01" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="editType" style="width: 100%">
            <el-option label="支出" value="expense" />
            <el-option label="收入" value="income" />
          </el-select>
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="editCategory" filterable allow-create default-first-option style="width: 100%">
            <el-option v-for="c in categories" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>
        <el-form-item label="日期">
          <el-date-picker
            v-model="editDate"
            type="date"
            value-format="YYYY-MM-DD"
            :clearable="false"
            style="width: 100%"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存修改</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'
import * as echarts from 'echarts'

const API_BASE = 'http://127.0.0.1:8000'
const categories = ['餐饮', '交通', '购物', '住房', '娱乐', '教育', '工资', '兼职', '投资', '其他']

// 获取本地今天日期（格式 YYYY-MM-DD）
function getToday() {
  const d = new Date()
  const y = d.getFullYear()
  const m = String(d.getMonth() + 1).padStart(2, '0')
  const day = String(d.getDate()).padStart(2, '0')
  return `${y}-${m}-${day}`
}

// 数据与筛选状态
const records = ref([])
const monthlyStats = ref([])
const selectedMonth = ref('') // 空字符串表示查看全部月份
const filterType = ref('all')

// 新增表单状态
const newTitle = ref('')
const newAmount = ref(null)
const newType = ref('expense')
const newCategory = ref('餐饮')
const newDate = ref(getToday())

// 编辑弹窗状态
const editDialogVisible = ref(false)
const editingId = ref(null)
const editTitle = ref('')
const editAmount = ref(0)
const editType = ref('expense')
const editCategory = ref('')
const editDate = ref('')

// 图表 DOM 引用与实例
const pieChartRef = ref(null)
const barChartRef = ref(null)
let pieChart = null
let barChart = null

// 1. 拉取账单列表 + 按月统计数据，并刷新图表
async function loadAll() {
  const params = selectedMonth.value ? { month: selectedMonth.value } : {}
  const [recordsRes, statsRes] = await Promise.all([
    axios.get(`${API_BASE}/records`, { params }),
    axios.get(`${API_BASE}/stats/monthly`),
  ])
  records.value = recordsRes.data
  monthlyStats.value = statsRes.data
  await nextTick()
  renderCharts()
}

// 2. 新增账单
async function add() {
  if (!newTitle.value.trim() || !newAmount.value) {
    ElMessage.warning('请填写名称和金额')
    return
  }
  await axios.post(`${API_BASE}/records`, {
    title: newTitle.value.trim(),
    amount: Number(newAmount.value),
    type: newType.value,
    category: newCategory.value || '其他',
    record_date: newDate.value,
  })
  newTitle.value = ''
  newAmount.value = null
  ElMessage.success('记账成功')
  await loadAll()
}

// 3. 删除账单（用 Element Plus 漂亮的确认框替代原生 confirm）
async function remove(id) {
  try {
    await ElMessageBox.confirm('确定要删除这条账单吗？删除后无法恢复。', '删除确认', {
      type: 'warning',
      confirmButtonText: '确定删除',
      cancelButtonText: '取消',
    })
  } catch {
    return // 用户点了取消
  }
  await axios.delete(`${API_BASE}/records/${id}`)
  ElMessage.success('已删除')
  await loadAll()
}

// 4. 打开编辑弹窗
function startEdit(item) {
  editingId.value = item.id
  editTitle.value = item.title
  editAmount.value = item.amount
  editType.value = item.type
  editCategory.value = item.category
  editDate.value = item.record_date || getToday()
  editDialogVisible.value = true
}

// 5. 保存修改
async function saveEdit() {
  if (!editTitle.value.trim() || !editAmount.value) {
    ElMessage.warning('名称和金额不能为空')
    return
  }
  await axios.put(`${API_BASE}/records/${editingId.value}`, {
    title: editTitle.value.trim(),
    amount: Number(editAmount.value),
    type: editType.value,
    category: editCategory.value || '其他',
    record_date: editDate.value,
  })
  editDialogVisible.value = false
  ElMessage.success('修改成功')
  await loadAll()
}

// 计算属性：总收入、总支出、结余、筛选后的明细
const totalIncome = computed(() =>
  records.value.filter((r) => r.type === 'income').reduce((s, r) => s + r.amount, 0)
)
const totalExpense = computed(() =>
  records.value.filter((r) => r.type === 'expense').reduce((s, r) => s + r.amount, 0)
)
const balance = computed(() => totalIncome.value - totalExpense.value)

const filteredRecords = computed(() => {
  if (filterType.value === 'all') return records.value
  return records.value.filter((item) => item.type === filterType.value)
})

// 绘制/更新两张 ECharts 图表
function renderCharts() {
  if (!pieChartRef.value || !barChartRef.value) return
  if (!pieChart) pieChart = echarts.init(pieChartRef.value)
  if (!barChart) barChart = echarts.init(barChartRef.value)

  // 左图：按分类聚合当前支出
  const categoryMap = {}
  for (const item of records.value) {
    if (item.type === 'expense') {
      categoryMap[item.category] = (categoryMap[item.category] || 0) + item.amount
    }
  }
  const pieData = Object.entries(categoryMap).map(([name, value]) => ({
    name,
    value: Number(value.toFixed(2)),
  }))

  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c} 元 ({d}%)' },
    legend: { bottom: 0 },
    title: pieData.length === 0
      ? { text: '暂无支出数据', left: 'center', top: 'center', textStyle: { color: '#9ca3af', fontSize: 14 } }
      : { text: '' },
    series: [
      {
        type: 'pie',
        radius: ['42%', '68%'],
        center: ['50%', '45%'],
        label: { formatter: '{b}\n{d}%' },
        data: pieData,
      },
    ],
  })

  // 右图：各月收入 vs 支出柱状图
  const months = monthlyStats.value.map((s) => s.month)
  const incomes = monthlyStats.value.map((s) => s.income)
  const expenses = monthlyStats.value.map((s) => s.expense)

  barChart.setOption({
    tooltip: { trigger: 'axis' },
    legend: { bottom: 0 },
    grid: { top: 20, left: 50, right: 20, bottom: 38 },
    xAxis: { type: 'category', data: months },
    yAxis: { type: 'value' },
    series: [
      { name: '收入', type: 'bar', data: incomes, itemStyle: { color: '#16a34a', borderRadius: [4, 4, 0, 0] } },
      { name: '支出', type: 'bar', data: expenses, itemStyle: { color: '#ef4444', borderRadius: [4, 4, 0, 0] } },
    ],
  })
}

// 窗口缩放时让图表自适应宽度
function handleResize() {
  pieChart?.resize()
  barChart?.resize()
}

onMounted(() => {
  loadAll()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  barChart?.dispose()
})
</script>

<!-- 用了 Element Plus 后，手写 CSS 骤减到不到 40 行！ -->
<style scoped>
.page {
  max-width: 1020px;
  margin: 28px auto;
  padding: 0 16px 40px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header h1 {
  margin: 0;
  font-size: 26px;
}

.section {
  margin-bottom: 16px;
}

.stat-label {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
}

.income { color: #16a34a; }
.expense { color: #ef4444; }
.balance { color: #2563eb; }

.chart-box {
  height: 260px;
  width: 100%;
}

.form-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}

.table-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-amount {
  font-weight: 700;
}
</style>
