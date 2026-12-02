import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const postSchema = z.object({
  title: z.string(),
  description: z.string(),
  date: z.coerce.date(),
  tags: z.array(z.string()).default([]),
  draft: z.boolean().default(false),
});

export const collections = {
  blog: defineCollection({
    loader: glob({ pattern: '**/*.md', base: './src/content/blog' }),
    schema: postSchema,
  }),
  research: defineCollection({
    loader: glob({ pattern: '**/*.md', base: './src/content/research' }),
    schema: postSchema,
  }),
  projects: defineCollection({
    loader: glob({ pattern: '**/*.md', base: './src/content/projects' }),
    schema: postSchema.extend({
      github: z.string().url().optional(),
      url: z.string().url().optional(),
      status: z.enum(['active', 'archived', 'wip']).default('active'),
      icon: z.enum(['github', 'gitlab', 'npm', 'web', 'terminal']).default('github'),
    }),
  }),
};
