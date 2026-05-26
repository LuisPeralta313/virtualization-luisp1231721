<template>
  <form class="form" @submit.prevent="handleSubmit">
    <h2>{{ editingId ? 'Editar partida' : 'Nueva partida' }}</h2>

    <div class="form-grid">
      <div class="field">
        <label for="date">Fecha <span class="req">*</span></label>
        <input id="date" v-model="form.date" type="date" required />
      </div>

      <div class="field">
        <label for="map">Mapa <span class="req">*</span></label>
        <select id="map" v-model="form.map" required>
          <option value="" disabled>Selecciona un mapa</option>
          <option v-for="m in MAPS" :key="m.slug" :value="m.slug">{{ m.name }}</option>
        </select>
        <div v-if="selectedMap" class="map-preview">
          <div class="map-thumb" :style="{ backgroundImage: `url(${selectedMap.image})` }" />
          <span class="map-thumb-name">{{ selectedMap.name }}</span>
        </div>
      </div>

      <div class="field">
        <label>Equipo <span class="req">*</span></label>
        <div class="toggle-group">
          <button type="button"
            :class="['toggle-btn', 'toggle-ct', { active: form.team === 'CT' }]"
            @click="form.team = 'CT'">CT</button>
          <button type="button"
            :class="['toggle-btn', 'toggle-t', { active: form.team === 'T' }]"
            @click="form.team = 'T'">T</button>
        </div>
      </div>

      <div class="field">
        <label>Resultado <span class="req">*</span></label>
        <div class="toggle-group">
          <button type="button"
            :class="['toggle-btn', 'toggle-win', { active: form.result === 'W' }]"
            @click="form.result = 'W'">Victoria</button>
          <button type="button"
            :class="['toggle-btn', 'toggle-loss', { active: form.result === 'L' }]"
            @click="form.result = 'L'">Derrota</button>
        </div>
      </div>

      <div class="field">
        <label for="kills">Kills <span class="req">*</span></label>
        <input id="kills" v-model.number="form.kills" type="number" min="0" required />
      </div>

      <div class="field">
        <label for="deaths">Deaths <span class="req">*</span></label>
        <input id="deaths" v-model.number="form.deaths" type="number" min="0" required />
      </div>

      <div class="field">
        <label for="assists">Assists <span class="req">*</span></label>
        <input id="assists" v-model.number="form.assists" type="number" min="0" required />
      </div>

      <div class="field">
        <label for="rating">Rating <span class="req">*</span></label>
        <input id="rating" v-model.number="form.rating" type="number" min="0" max="5" step="0.01" required />
      </div>
    </div>

    <div class="field field-notes">
      <label for="notes">Notas (opcional)</label>
      <textarea id="notes" v-model="form.notes" placeholder="Observaciones de la partida…" rows="2" />
    </div>

    <div class="form-actions">
      <button type="submit" class="btn-primary" :disabled="saving || !isValid">
        {{ saving ? 'Guardando…' : (editingId ? 'Guardar cambios' : 'Agregar match') }}
      </button>
      <button v-if="editingId" type="button" class="btn-cancel" @click="$emit('cancel')">
        Cancelar
      </button>
    </div>
  </form>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { MAPS, MAP_BY_SLUG } from '../data/maps.js'

const props = defineProps({
  editingId:   { type: String,  default: null },
  initialData: { type: Object,  default: null },
  saving:      { type: Boolean, default: false },
})

const emit = defineEmits(['submit', 'cancel'])

const emptyForm = () => ({
  date:    new Date().toISOString().slice(0, 10),
  map:     '',
  team:    'CT',
  result:  'W',
  kills:   0,
  deaths:  0,
  assists: 0,
  rating:  1.00,
  notes:   '',
})

const form = ref(emptyForm())

watch(() => props.initialData, (val) => {
  form.value = val ? { ...emptyForm(), ...val } : emptyForm()
}, { immediate: true })

const selectedMap = computed(() => MAP_BY_SLUG[form.value.map] ?? null)

const isValid = computed(() =>
  form.value.date !== '' &&
  form.value.map  !== ''
)

function handleSubmit() {
  if (!isValid.value) return
  emit('submit', { ...form.value })
}
</script>

<style scoped>
.form {
  background: #1e1e1e;
  border: 1px solid #333;
  border-radius: 12px;
  padding: 1.5rem;
  margin-bottom: 2.5rem;
}

h2 {
  color: #f5b300;
  font-size: 0.95rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin: 0 0 1.25rem;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(175px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
}

.field-notes { margin-bottom: 0; }

label {
  font-size: 0.75rem;
  font-weight: 600;
  color: #888;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.req { color: #e53e3e; }

input[type="date"],
input[type="number"],
select,
textarea {
  background: #2a2a2a;
  border: 1px solid #444;
  border-radius: 6px;
  color: #e2e2e2;
  font-size: 0.92rem;
  padding: 0.5rem 0.75rem;
  outline: none;
  transition: border-color 0.15s;
  font-family: inherit;
  width: 100%;
}

input:focus,
select:focus,
textarea:focus { border-color: #f5b300; }

select option { background: #2a2a2a; }

textarea { resize: vertical; min-height: 54px; }

.map-preview {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.2rem;
}

.map-thumb {
  width: 48px;
  height: 30px;
  border-radius: 4px;
  background-size: cover;
  background-position: center;
  background-color: #333;
  flex-shrink: 0;
}

.map-thumb-name {
  font-size: 0.78rem;
  color: #aaa;
}

.toggle-group {
  display: flex;
  gap: 0.4rem;
}

.toggle-btn {
  flex: 1;
  padding: 0.42rem 0.4rem;
  border: 1px solid #555;
  border-radius: 6px;
  background: #2a2a2a;
  color: #777;
  font-size: 0.82rem;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.12s;
}

.toggle-btn:hover { border-color: #888; color: #ccc; }

.toggle-ct.active   { background: #5d9bd1; border-color: #5d9bd1; color: #fff; }
.toggle-t.active    { background: #d4a554; border-color: #d4a554; color: #1a1a1a; }
.toggle-win.active  { background: #38a169; border-color: #38a169; color: #fff; }
.toggle-loss.active { background: #e53e3e; border-color: #e53e3e; color: #fff; }

.form-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 1.25rem;
}

.btn-primary,
.btn-cancel {
  padding: 0.58rem 1.5rem;
  border: none;
  border-radius: 7px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s;
}

.btn-primary {
  background: #f5b300;
  color: #1a1a1a;
}

.btn-primary:disabled    { opacity: 0.45; cursor: default; }
.btn-primary:not(:disabled):hover { opacity: 0.88; }

.btn-cancel {
  background: #3a3a3a;
  color: #aaa;
}

.btn-cancel:hover { opacity: 0.8; }
</style>
