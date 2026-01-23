
import React from 'react';
import { GalaxyType, GalaxyMetadata } from './types';

export const MOCK_GALAXIES: GalaxyMetadata[] = [
  {
    id: 'G-10293',
    name: 'NGC 1300',
    type: GalaxyType.BARRED_SPIRAL,
    redshift: 0.005,
    ra: 49.91,
    dec: -19.41,
    magnitude: 11.4,
    similarityScore: 0.98,
    imageUrl: 'https://picsum.photos/seed/galaxy1/400/400',
    distanceMpc: 18.8
  },
  {
    id: 'G-22831',
    name: 'Messier 87',
    type: GalaxyType.ELLIPTICAL,
    redshift: 0.004,
    ra: 187.71,
    dec: 12.39,
    magnitude: 9.6,
    similarityScore: 0.94,
    imageUrl: 'https://picsum.photos/seed/galaxy2/400/400',
    distanceMpc: 16.4
  },
  {
    id: 'G-99382',
    name: 'IC 1101',
    type: GalaxyType.ELLIPTICAL,
    redshift: 0.078,
    ra: 233.74,
    dec: 5.74,
    magnitude: 14.7,
    similarityScore: 0.89,
    imageUrl: 'https://picsum.photos/seed/galaxy3/400/400',
    distanceMpc: 320
  },
  {
    id: 'G-44512',
    name: 'Pinwheel Galaxy',
    type: GalaxyType.SPIRAL,
    redshift: 0.0008,
    ra: 210.8,
    dec: 54.35,
    magnitude: 7.9,
    similarityScore: 0.85,
    imageUrl: 'https://picsum.photos/seed/galaxy4/400/400',
    distanceMpc: 6.4
  },
  {
    id: 'G-00321',
    name: 'Sombrero Galaxy',
    type: GalaxyType.LENTICULAR,
    redshift: 0.003,
    ra: 190.0,
    dec: -11.6,
    magnitude: 8.0,
    similarityScore: 0.82,
    imageUrl: 'https://picsum.photos/seed/galaxy5/400/400',
    distanceMpc: 9.5
  },
  {
    id: 'G-55123',
    name: 'Tadpole Galaxy',
    type: GalaxyType.IRREGULAR,
    redshift: 0.03,
    ra: 241.0,
    dec: 55.4,
    magnitude: 14.4,
    similarityScore: 0.78,
    imageUrl: 'https://picsum.photos/seed/galaxy6/400/400',
    distanceMpc: 128
  }
];
