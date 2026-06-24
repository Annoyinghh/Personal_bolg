package com.blog.controller;

import com.blog.dto.ArticleDTO;
import com.blog.service.ArticleService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/articles")
@RequiredArgsConstructor
public class ArticleController {
    private final ArticleService articleService;

    @PostMapping
    @PreAuthorize("isAuthenticated()")
    public ResponseEntity<ArticleDTO> createArticle(@Valid @RequestBody ArticleDTO articleDTO) {
        return ResponseEntity.ok(articleService.createArticle(articleDTO));
    }

    @PutMapping("/{id}")
    @PreAuthorize("isAuthenticated()")
    public ResponseEntity<ArticleDTO> updateArticle(@PathVariable Long id, @Valid @RequestBody ArticleDTO articleDTO) {
        return ResponseEntity.ok(articleService.updateArticle(id, articleDTO));
    }

    @DeleteMapping("/{id}")
    @PreAuthorize("isAuthenticated()")
    public ResponseEntity<?> deleteArticle(@PathVariable Long id) {
        articleService.deleteArticle(id);
        return ResponseEntity.ok().build();
    }

    @GetMapping("/{id}")
    public ResponseEntity<ArticleDTO> getArticleById(@PathVariable Long id) {
        articleService.incrementViewCount(id);
        return ResponseEntity.ok(articleService.getArticleById(id));
    }

    @GetMapping
    public ResponseEntity<Page<ArticleDTO>> getAllArticles(Pageable pageable) {
        return ResponseEntity.ok(articleService.getAllArticles(pageable));
    }

    @GetMapping("/my")
    @PreAuthorize("isAuthenticated()")
    public ResponseEntity<Page<ArticleDTO>> getMyArticles(Pageable pageable) {
        return ResponseEntity.ok(articleService.getMyArticles(pageable));
    }

    @GetMapping("/author/{authorId}")
    public ResponseEntity<Page<ArticleDTO>> getArticlesByAuthor(@PathVariable Long authorId, Pageable pageable) {
        return ResponseEntity.ok(articleService.getArticlesByAuthor(authorId, pageable));
    }

    @GetMapping("/search")
    public ResponseEntity<Page<ArticleDTO>> searchArticles(@RequestParam String keyword, Pageable pageable) {
        return ResponseEntity.ok(articleService.searchArticles(keyword, pageable));
    }

    @GetMapping("/tag/{tag}")
    public ResponseEntity<Page<ArticleDTO>> getArticlesByTag(@PathVariable String tag, Pageable pageable) {
        return ResponseEntity.ok(articleService.getArticlesByTag(tag, pageable));
    }

    @GetMapping("/top")
    public ResponseEntity<List<ArticleDTO>> getPopularArticles() {
        return ResponseEntity.ok(articleService.getPopularArticles());
    }
} 