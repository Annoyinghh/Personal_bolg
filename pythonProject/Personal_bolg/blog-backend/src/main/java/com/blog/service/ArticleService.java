package com.blog.service;

import com.blog.dto.ArticleDTO;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.util.List;

public interface ArticleService {
    ArticleDTO createArticle(ArticleDTO articleDTO);
    ArticleDTO updateArticle(Long id, ArticleDTO articleDTO);
    void deleteArticle(Long id);
    ArticleDTO getArticleById(Long id);
    Page<ArticleDTO> getAllArticles(Pageable pageable);
    Page<ArticleDTO> getMyArticles(Pageable pageable);
    Page<ArticleDTO> getArticlesByAuthor(Long authorId, Pageable pageable);
    Page<ArticleDTO> searchArticles(String keyword, Pageable pageable);
    Page<ArticleDTO> getArticlesByTag(String tag, Pageable pageable);
    List<ArticleDTO> getPopularArticles();
    void incrementViewCount(Long id);
} 