<template>
  <div class="card" :class="{ 'card-hover': true }">
    <div class="card-bg">
      <img v-if="mapData?.image" :src="mapData.image" :alt="mapData.name" class="card-img" />
      <div v-else class="card-placeholder">
        <span class="placeholder-name">{{ mapData?.name ?? match.map }}</span>
      </div>
    </div>

    <div class="card-overlay" />

    <div class="card-header">
      <span class="badge" :class="'badge-team-' + match.team.toLowerCase()">{{ match.team }}</span>
      <span class="badge" :class="match.result === 'W' ? 'badge-win' : 'badge-loss'">{{ match.result }}</span>
    </div>

    <div class="card-body">
      <div class="map-name">{{ mapData?.name ?? match.map }}</div>
      <div class="match-date">{{ match.date }}</div>
      <div class="stats">
        <div class="stat">
          <span class="stat-value">{{ match.kills }}</span>
          <span class="stat-label">K</span>
        </div>
        <span class="stat-sep">/</span>
        <div class="stat">
          <span class="stat-value">{{ match.deaths }}</span>
          <span class="stat-label">D</span>
        </div>
        <span class="stat-sep">/</span>
        <div class="stat">
          <span class="stat-value">{{ match.assists }}</span>
          <span class="stat-label">A</span>
        </div>
        <div class="rating">
          <span class="rating-value">{{ (+match.rating).toFixed(2) }}</span>
          <span class="stat-label">RTG</span>
        </div>
      </div>
    </div>

    <div class="card-footer">
      <span v-if="match.notes" class="notes">{{ match.notes }}</span>
      <div class="card-actions">
        <button class="btn-edit" @click="$emit('edit', match)">Editar</button>
        <button class="btn-delete" @click="$emit('delete', match._id)">Eliminar</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { MAP_BY_SLUG } from '../data/maps.js'

const props = defineProps({
  match: { type: Object, required: true },
})

defineEmits(['edit', 'delete'])

const mapData = computed(() => MAP_BY_SLUG[props.match.map] ?? null)
</script>

<style scoped>
.card {
  position: relative;
  border-radius: 10px;
  overflow: hidden;
  aspect-ratio: 4 / 3;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  transition: transform 0.15s, box-shadow 0.15s;
}

.card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5);
}

/* Background image layer */
.card-bg {
  position: absolute;
  inset: 0;
}

.card-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  object-position: center;
  display: block;
}

.card-placeholder {
  width: 100%;
  height: 100%;
  background-color: #222;
  display: flex;
  align-items: center;
  justify-content: center;
}

.placeholder-name {
  font-size: 1.6rem;
  font-weight: 800;
  color: #3a3a3a;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  user-select: none;
}

/* Dark gradient overlay */
.card-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to bottom,
    rgba(0,0,0,0.55) 0%,
    rgba(0,0,0,0.2) 40%,
    rgba(0,0,0,0.78) 100%
  );
  pointer-events: none;
}

/* Content layers sit above the overlay */
.card-header,
.card-body,
.card-footer {
  position: relative;
  z-index: 1;
  padding: 0.7rem 0.9rem;
}

.card-header {
  display: flex;
  justify-content: space-between;
}

.badge {
  font-size: 0.68rem;
  font-weight: 700;
  padding: 0.18rem 0.55rem;
  border-radius: 4px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}

.badge-team-ct { background: #5d9bd1; color: #fff; }
.badge-team-t  { background: #d4a554; color: #1a1a1a; }
.badge-win     { background: #38a169; color: #fff; }
.badge-loss    { background: #e53e3e; color: #fff; }

.card-body { padding-bottom: 0; }

.map-name {
  font-size: 1.2rem;
  font-weight: 700;
  color: #fff;
  text-shadow: 0 1px 4px rgba(0,0,0,0.7);
  line-height: 1.2;
}

.match-date {
  font-size: 0.76rem;
  color: #ccc;
  margin-top: 0.12rem;
}

.stats {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  margin-top: 0.55rem;
}

.stat {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-value {
  font-size: 1.25rem;
  font-weight: 700;
  color: #fff;
  line-height: 1;
}

.stat-label {
  font-size: 0.6rem;
  color: #aaa;
  text-transform: uppercase;
  margin-top: 0.08rem;
}

.stat-sep {
  color: #666;
  font-size: 0.95rem;
  align-self: flex-start;
  margin-top: 0.08rem;
}

.rating {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-left: auto;
}

.rating-value {
  font-size: 1.4rem;
  font-weight: 700;
  color: #f5b300;
  line-height: 1;
}

.card-footer {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  padding-top: 0.35rem;
}

.notes {
  font-size: 0.75rem;
  color: #bbb;
  font-style: italic;
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.card-actions {
  display: flex;
  gap: 0.4rem;
}

button {
  padding: 0.26rem 0.65rem;
  border: none;
  border-radius: 5px;
  font-size: 0.74rem;
  font-weight: 600;
  cursor: pointer;
  transition: opacity 0.15s;
}

button:hover { opacity: 0.8; }

.btn-edit   { background: #4a5568; color: #fff; }
.btn-delete { background: #e53e3e; color: #fff; }
</style>
