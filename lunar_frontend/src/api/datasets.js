import { DATASET_PRESETS } from '@/store/datasets'

export const listDatasets = async () => JSON.parse(JSON.stringify(DATASET_PRESETS))
