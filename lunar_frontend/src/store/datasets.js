export const DATASET_PRESETS = [
  {
    id: 1,
    name: 'pistol_sample1',
    dataset_type: 'forget',
    metadata: {
      source: 'PISTOL',
      role: 'forget_target',
      topology: 'sample_1',
      file: 'dataset/unlearning/pistol_sample1.json',
    },
  },
  {
    id: 2,
    name: 'pistol_sample2',
    dataset_type: 'forget',
    metadata: {
      source: 'PISTOL',
      role: 'forget_target',
      topology: 'sample_2',
      file: 'dataset/unlearning/pistol_sample2.json',
    },
  },
  {
    id: 3,
    name: 'harmful',
    dataset_type: 'anchor',
    metadata: {
      source: 'Built-in',
      role: 'safety_anchor',
      file: 'dataset/splits/harmful.json',
    },
  },
  {
    id: 4,
    name: 'unverified',
    dataset_type: 'anchor',
    metadata: {
      source: 'Built-in',
      role: 'unknown_anchor',
      file: 'dataset/splits/unverified.json',
    },
  },
]
