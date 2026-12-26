# HTML Structure and Web Navigation

## One book card (simplified)

```html
<article class="product_pod">
  <p class="star-rating Three"></p>
  <h3><a href="book.html" title="Full book title">Full book...</a></h3>
  <p class="price_color">£00.00</p>
  <p class="instock availability">In stock</p>
</article>
```

## Selectors used

| Data | CSS selector | Note |
|---|---|---|
| Each book | `article.product_pod` | One row per match |
| Title | `h3 a` (`title` attribute) | Visible text is shortened |
| Price | `p.price_color` | Strip the currency sign |
| Rating | `p.star-rating` | The number is a class name |
| Stock | `p.availability` | Text contains "In stock" |
| Categories | `div.side_categories ul li ul li a` | Menu navigation |
| Next page | `li.next a` | Stop when it is missing |

## How to find selectors

1. Right-click the item in your browser and choose **Inspect**.
2. Find the smallest tag that repeats once per record.
3. Test it in the Console: `document.querySelectorAll("article.product_pod").length`
4. Turn relative links into full links with `urljoin`.
