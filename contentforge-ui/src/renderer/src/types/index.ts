interface ElectronAPI {
  bridgeUrl: string
  platform: string
}

declare global {
  interface Window {
    contentForge: ElectronAPI
  }
}

export interface Source {
  id: string
  type: string
  title: string
  status: string
  raw_content?: string
  metadata?: string
}

export interface Extraction {
  id: string
  source_id: string
  framework: string
  one_line_summary: string
  key_points: string
  key_data: string
  raw_structure: string
}

export interface GeneratedContent {
  id: string
  extraction_id: string
  platform: string
  title: string
  body: string
  title_candidates: string
  qa_score: number
  qa_report: string
  status: string
}

export interface Stats {
  total_sources: number
  total_contents: number
  by_platform: Record<string, number>
}
