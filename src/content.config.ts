import { defineCollection } from 'astro:content';
import { glob } from 'astro/loaders';
import { z } from 'astro/zod';

const blog = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(),
    date: z.coerce.date(),
    updatedDate: z.coerce.date().optional(),
    description: z.string().optional(),
    externalUrl: z.string().url().optional(),
    tags: z.array(z.string()).default([]),
    draft: z.boolean().default(false),
  }),
});

const library = defineCollection({
  loader: glob({ pattern: '**/*.md', base: './src/content/library' }),
  schema: z.object({
    title: z.string(),
    author: z.string(),
    summary: z.string(),
    cover: z.string().optional(),
    date: z.coerce.date().optional(),
    status: z.enum(['reading', 'completed']).default('completed'),
    totalChapters: z.number().optional(),
    chapters: z
      .array(
        z.object({
          number: z.string(),
          title: z.string(),
          anchor: z.string().optional(),
          published: z.boolean().default(true),
        }),
      )
      .default([]),
  }),
});

export const collections = {
  blog,
  library,
};
