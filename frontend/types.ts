
export interface GalaxyProfile {
  filename: string;
  ra: number;
  dec: number;
  gz2_class: string;
  p_smooth: number;
  p_features: number;
  p_bar: number;
  p_spiral: number;
}

export interface BackendResult {
  filename: string;
  similarity: number;
  cataloged: boolean;
  profile: GalaxyProfile;
}

export interface NeighborhoodStats {
  mean_spiral: number;
  mean_bar: number;
  mean_smooth: number;
  bar_fraction: number;
  sky_dispersion: {
    ra: number;
    dec: number;
  };
}

export interface SearchResponse {
  query_image: string;
  results: BackendResult[];
  neighborhood: NeighborhoodStats;
}

export enum GalaxyType {
  SPIRAL = 'Spiral',
  ELLIPTICAL = 'Elliptical',
  LENTICULAR = 'Lenticular',
  IRREGULAR = 'Irregular',
  BARRED_SPIRAL = 'Barred Spiral'
}

/**
 * Metadata for galaxy objects used in mocks and scientific insights.
 * Added to fix "Module './types' has no exported member 'GalaxyMetadata'" errors.
 */
export interface GalaxyMetadata {
  id: string;
  name: string;
  type: GalaxyType;
  redshift: number;
  ra: number;
  dec: number;
  magnitude: number;
  similarityScore: number;
  imageUrl: string;
  distanceMpc: number;
}

export type ViewMode = 'LANDING' | 'OBSERVATORY';
