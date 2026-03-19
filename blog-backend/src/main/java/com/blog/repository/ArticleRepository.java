package com.blog.repository;

import com.blog.entity.Article;
import com.blog.entity.User;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface ArticleRepository extends JpaRepository<Article, Long> {
    Page<Article> findByPublishedTrue(Pageable pageable);
    
    Page<Article> findByAuthor(User author, Pageable pageable);
    
    Page<Article> findByAuthorAndPublishedTrue(User author, Pageable pageable);
    
    Page<Article> findByTitleContainingAndPublishedTrue(String keyword, Pageable pageable);
    
    Page<Article> findByTagsContainingAndPublishedTrue(String tag, Pageable pageable);
    
    @Query("SELECT a FROM Article a WHERE a.published = true ORDER BY a.viewCount DESC LIMIT 5")
    List<Article> findTop5ByPublishedTrueOrderByViewCountDesc();

    Page<Article> findByTitleContainingOrContentContaining(String title, String content, Pageable pageable);

    Page<Article> findByTagsContaining(String tag, Pageable pageable);

    List<Article> findTop10ByOrderByViewCountDesc();
} 