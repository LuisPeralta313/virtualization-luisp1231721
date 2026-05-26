const mapImages = import.meta.glob(
  '../assets/maps/*.{jpg,jpeg,png,webp,avif}',
  { eager: true, query: '?url', import: 'default' }
)

const imageBySlug = {}
for (const path in mapImages) {
  const filename = path.split('/').pop()
  const slug = filename.split('.')[0].toLowerCase()
  imageBySlug[slug] = mapImages[path]
}

export const MAPS = [
  { slug: 'dust2',   name: 'Dust 2',  image: imageBySlug.dust2   ?? null },
  { slug: 'mirage',  name: 'Mirage',  image: imageBySlug.mirage  ?? null },
  { slug: 'inferno', name: 'Inferno', image: imageBySlug.inferno ?? null },
  { slug: 'nuke',    name: 'Nuke',    image: imageBySlug.nuke    ?? null },
  { slug: 'ancient', name: 'Ancient', image: imageBySlug.ancient ?? null },
  { slug: 'anubis',  name: 'Anubis',  image: imageBySlug.anubis  ?? null },
  { slug: 'train',   name: 'Train',   image: imageBySlug.train   ?? null },
]

export const MAP_BY_SLUG = Object.fromEntries(MAPS.map(m => [m.slug, m]))
