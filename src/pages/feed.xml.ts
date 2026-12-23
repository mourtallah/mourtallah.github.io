import rss from '@astrojs/rss';
import { getCollection } from 'astro:content';
import type { APIContext } from 'astro';

export async function GET(context: APIContext) {
  const posts = (await getCollection('blog', ({ data }) => !data.draft)).sort(
    (a, b) => b.data.date.valueOf() - a.data.date.valueOf(),
  );

  return rss({
    title: 'The Mind of Mourtallah (pronounced Moo-tuh-LAH)',
    description:
      'vc, data, infra, ml & arts of all kind || somewhere chillin on Shadow Moses Island',
    site: context.site ?? 'https://www.mourtallah.com',
    items: posts.map((post) => ({
      title: post.data.title,
      pubDate: post.data.date,
      description: post.data.description ?? '',
      link: post.data.externalUrl ?? `/blog/${post.id}/`,
    })),
  });
}
