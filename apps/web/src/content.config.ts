import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const pages = defineCollection({
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/pages' }),
  schema: z.object({
    title: z.string(),
    description: z.string(),
    heroImage: z.string().optional(),
    heroAlt: z.string().optional(),
    order: z.number().default(0),
    lang: z.enum(['es', 'pt']).default('es'),
    draft: z.boolean().default(false),
    seo: z.object({
      title: z.string().optional(),
      description: z.string().optional(),
      ogImage: z.string().optional(),
      noindex: z.boolean().default(false),
      nofollow: z.boolean().default(false),
    }).optional(),
  }),
});

const products = defineCollection({
  loader: glob({ pattern: '**/*.json', base: './src/content/products' }),
  schema: z.object({
    id: z.string(),
    name: z.string(),
    description: z.string(),
    shortDescription: z.string().optional(),
    price: z.number().positive(),
    listPrice: z.number().positive().optional(),
    image: z.string(),
    images: z.array(z.string()).optional(),
    category: z.string(),
    tags: z.array(z.string()).optional(),
    stock: z.number().int().nonnegative().default(999),
    active: z.boolean().default(true),
    featured: z.boolean().default(false),
    requiresAgeVerification: z.boolean().default(false),
    specifications: z.record(z.string()).optional(),
    documents: z.array(z.object({
      name: z.string(),
      url: z.string(),
      type: z.enum(['pdf', 'image', 'link']),
    })).optional(),
  }),
});

export const collections = { pages, products };