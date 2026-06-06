package com.example.news.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.*;

public interface NewsService {

    Page<NewsVO> listNews(long page, long pageSize, String keyword, String status, Long categoryId);

    NewsVO getNewsById(Long id);

    NewsVO createNews(NewsCreateRequest request, Long authorId);

    NewsVO updateNews(Long id, NewsUpdateRequest request);

    void deleteNews(Long id);

    void submitNews(Long id);

    void approveNews(Long id);

    void rejectNews(Long id, String reason);

    void publishNews(Long id);

    void unpublishNews(Long id);
}
