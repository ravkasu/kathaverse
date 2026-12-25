"""Static website for a channel: every approved or uploaded video with its story as a blog post.

  python -m pipeline.site kathaverse     # -> site/kathaverse/index.html

Reads only channels/<ch>/approved and channels/<ch>/uploaded (never review/ or work/), so
nothing you haven't approved ever appears on the site. Plain HTML/CSS/JS, no server needed;
the same folder can later be hosted anywhere static (GitHub Pages, Netlify, Cloudflare Pages).
"""
