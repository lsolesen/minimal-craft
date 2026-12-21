Gem::Specification.new do |spec|
  spec.name          = "minimal-craft"
  spec.version       = "1.0.8"
  spec.authors       = ["Lars Olesen", "Michael Rose"]

  spec.summary       = "A modern, zero-jQuery Jekyll 4 theme built on Minimal Mistakes."
  spec.homepage      = "[https://github.com/lsolesen/minimal-craft](https://github.com/lsolesen/minimal-craft)"
  spec.license       = "MIT"

  spec.metadata["plugin_type"] = "theme"

  spec.files = `git ls-files -z`.split("\x0").select do |f|
    f.match(%r{^(assets|_(data|includes|layouts|sass)/|_config\.yml$|(LICENSE|README|CHANGELOG)(\.(txt|md|markdown))?$)}i)
  end

  spec.add_runtime_dependency "jekyll", ">= 4.2", "< 5.0"
  spec.add_runtime_dependency "jekyll-paginate", "~> 1.1"
  spec.add_runtime_dependency "jekyll-sitemap", "~> 1.4"
  spec.add_runtime_dependency "jekyll-feed", "~> 0.17"
  spec.add_runtime_dependency "jekyll-include-cache", "~> 0.2"

  spec.add_development_dependency "bundler"
end
