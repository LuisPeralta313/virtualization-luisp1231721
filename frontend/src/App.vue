<template>
  <div class="app">
    <header class="header">
      <div class="header-inner">
        <h1 class="title">CS2 Match Tracker</h1>
        <p class="subtitle">Tus partidas, tus stats</p>
      </div>
    </header>

    <main class="main">
      <div v-if="error" class="error-banner">
        <span>{{ error }}</span>
        <button class="error-close" @click="error = null">✕</button>
      </div>

      <section ref="formRef">
        <MatchForm
          :editing-id="editingId"
          :initial-data="editingData"
          :saving="saving"
          @submit="handleSubmit"
          @cancel="cancelEdit"
        />
      </section>

      <section>
        <h2 class="section-title">
          Partidas
          <span v-if="!loading" class="match-count">{{ matches.length }}</span>
        </h2>

        <div v-if="loading" class="cards-grid">
          <div v-for="n in 3" :key="n" class="skeleton-card" />
        </div>

        <div v-else-if="matches.length === 0" class="empty-state">
          <p class="empty-msg">Sin partidas registradas aún.</p>
          <p class="empty-cta">¡Agrega tu primera partida arriba!</p>
        </div>

        <div v-else class="cards-grid">
          <MatchCard
            v-for="match in matches"
            :key="match._id"
            :match="match"
            @edit="startEdit"
            @delete="remove"
          />
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import MatchCard from './components/MatchCard.vue'
import MatchForm from './components/MatchForm.vue'
import { getMatches, createMatch, updateMatch, deleteMatch } from './api.js'

const matches     = ref([])
const loading     = ref(false)
const saving      = ref(false)
const error       = ref(null)
const editingId   = ref(null)
const editingData = ref(null)
const formRef     = ref(null)

async function fetchMatches() {
  loading.value = true
  error.value   = null
  try {
    matches.value = await getMatches()
  } catch (e) {
    error.value = `Error al cargar las partidas: ${e.message}`
  } finally {
    loading.value = false
  }
}

async function handleSubmit(data) {
  saving.value = true
  error.value  = null
  try {
    if (editingId.value) {
      await updateMatch(editingId.value, data)
    } else {
      await createMatch(data)
    }
    cancelEdit()
    await fetchMatches()
  } catch (e) {
    error.value = `Error al guardar: ${e.message}`
  } finally {
    saving.value = false
  }
}

function startEdit(match) {
  editingId.value   = match._id
  editingData.value = { ...match }
  formRef.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
}

function cancelEdit() {
  editingId.value   = null
  editingData.value = null
}

async function remove(id) {
  if (!confirm('¿Eliminar esta partida?')) return
  error.value = null
  try {
    await deleteMatch(id)
    await fetchMatches()
  } catch (e) {
    error.value = `Error al eliminar: ${e.message}`
  }
}

onMounted(fetchMatches)
</script>

<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

body {
  background: #111;
  color: #e2e2e2;
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
  min-height: 100vh;
}

::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #1a1a1a; }
::-webkit-scrollbar-thumb { background: #444; border-radius: 3px; }
</style>

<style scoped>
.app { min-height: 100vh; }

.header {
  background: linear-gradient(135deg, #1a1a1a 0%, #0d0d0d 100%);
  border-bottom: 2px solid #f5b300;
  padding: 2rem 1.5rem 1.5rem;
}

.header-inner {
  max-width: 1100px;
  margin: 0 auto;
}

.title {
  font-size: 2rem;
  font-weight: 800;
  color: #f5b300;
  letter-spacing: -0.02em;
}

.subtitle {
  color: #666;
  font-size: 0.92rem;
  margin-top: 0.25rem;
}

.main {
  max-width: 1100px;
  margin: 0 auto;
  padding: 2rem 1.5rem;
}

.error-banner {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #2d1515;
  border: 1px solid #e53e3e;
  color: #fc8181;
  border-radius: 8px;
  padding: 0.75rem 1rem;
  margin-bottom: 1.5rem;
  font-size: 0.88rem;
}

.error-close {
  background: none;
  border: none;
  color: #fc8181;
  cursor: pointer;
  font-size: 1rem;
  padding: 0 0.2rem;
  line-height: 1;
}

.section-title {
  font-size: 0.9rem;
  font-weight: 700;
  color: #f5b300;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 1rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.match-count {
  background: #2a2a2a;
  color: #666;
  font-size: 0.72rem;
  padding: 0.12rem 0.5rem;
  border-radius: 20px;
}

.cards-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 1rem;
}

.skeleton-card {
  height: 200px;
  border-radius: 10px;
  background: linear-gradient(90deg, #1e1e1e 25%, #272727 50%, #1e1e1e 75%);
  background-size: 400% 100%;
  animation: shimmer 1.4s infinite;
}

@keyframes shimmer {
  0%   { background-position: 100% 0; }
  100% { background-position: -100% 0; }
}

.empty-state {
  text-align: center;
  padding: 3rem 1rem;
  border: 1px dashed #2e2e2e;
  border-radius: 12px;
}

.empty-msg { color: #555; font-size: 1rem; }
.empty-cta { color: #444; font-size: 0.88rem; margin-top: 0.5rem; }

@media (max-width: 600px) {
  .title { font-size: 1.5rem; }
  .cards-grid { grid-template-columns: 1fr; }
}
</style>
