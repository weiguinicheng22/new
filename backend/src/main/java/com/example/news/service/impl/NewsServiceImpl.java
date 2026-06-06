package com.example.news.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.NewsCreateRequest;
import com.example.news.dto.NewsUpdateRequest;
import com.example.news.dto.NewsVO;
import com.example.news.entity.Category;
import com.example.news.entity.News;
import com.example.news.mapper.CategoryMapper;
import com.example.news.mapper.NewsMapper;
import com.example.news.mapper.UserMapper;
import com.example.news.service.NewsService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.util.List;

@Service
@RequiredArgsConstructor
public class NewsServiceImpl implements NewsService {

    private final NewsMapper newsMapper;
    private final UserMapper userMapper;
    private final CategoryMapper categoryMapper;

    @Override
    public Page<NewsVO> listNews(long pageNumber, long pageSize, String keyword, String status, Long categoryId) {
        LambdaQueryWrapper<News> wrapper = new LambdaQueryWrapper<News>()
                .eq(categoryId != null, News::getCategoryId, categoryId)
                .eq(StringUtils.hasText(status), News::getStatus, status)
                .and(StringUtils.hasText(keyword), w -> w
                        .like(News::getTitle, keyword)
                        .or()
                        .like(News::getSummary, keyword))
                .orderByDesc(News::getIsTop)
                .orderByDesc(News::getCreateTime);

        Page<News> page = new Page<>(pageNumber, pageSize);
        Page<News> result = newsMapper.selectPage(page, wrapper);

        List<NewsVO> records = result.getRecords().stream().map(this::toVO).toList();
        Page<NewsVO> voPage = new Page<>(pageNumber, pageSize, result.getTotal());
        voPage.setRecords(records);
        return voPage;
    }

    @Override
    public NewsVO getNewsById(Long id) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }
        news.setViewCount(news.getViewCount() + 1);
        newsMapper.update(null, new LambdaUpdateWrapper<News>()
                .eq(News::getId, id)
                .setSql("view_count = view_count + 1"));
        return toVO(news);
    }

    @Override
    @Transactional
    public NewsVO createNews(NewsCreateRequest request, Long authorId) {
        News news = new News();
        news.setTitle(request.getTitle());
        news.setContent(request.getContent());
        news.setSummary(request.getSummary());
        news.setCoverUrl(request.getCoverUrl());
        news.setCategoryId(request.getCategoryId());
        news.setAuthorId(authorId);
        news.setStatus(request.getStatus() != null ? request.getStatus() : "draft");
        news.setIsTop(request.getIsTop() != null && request.getIsTop() ? 1 : 0);
        news.setViewCount(0L);
        newsMapper.insert(news);
        return toVO(news);
    }

    @Override
    @Transactional
    public NewsVO updateNews(Long id, NewsUpdateRequest request) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }

        if (StringUtils.hasText(request.getTitle())) news.setTitle(request.getTitle());
        if (request.getContent() != null) news.setContent(request.getContent());
        if (request.getSummary() != null) news.setSummary(request.getSummary());
        if (request.getCoverUrl() != null) news.setCoverUrl(request.getCoverUrl());
        if (request.getCategoryId() != null) news.setCategoryId(request.getCategoryId());
        if (request.getStatus() != null) news.setStatus(request.getStatus());
        if (request.getIsTop() != null) news.setIsTop(request.getIsTop() ? 1 : 0);
        newsMapper.updateById(news);

        return toVO(news);
    }

    @Override
    @Transactional
    public void deleteNews(Long id) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }
        newsMapper.deleteById(id);
    }

    @Override
    @Transactional
    public void submitNews(Long id) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }
        if (!"draft".equals(news.getStatus()) && !"rejected".equals(news.getStatus())) {
            throw BusinessException.badRequest("只有草稿或已驳回的新闻才能提交审核");
        }
        news.setStatus("pending");
        newsMapper.updateById(news);
    }

    @Override
    @Transactional
    public void approveNews(Long id) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }
        if (!"pending".equals(news.getStatus())) {
            throw BusinessException.badRequest("只有待审核的新闻才能通过");
        }
        news.setStatus("approved");
        newsMapper.updateById(news);
    }

    @Override
    @Transactional
    public void rejectNews(Long id, String reason) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }
        if (!"pending".equals(news.getStatus())) {
            throw BusinessException.badRequest("只有待审核的新闻才能驳回");
        }
        news.setStatus("rejected");
        news.setRejectReason(reason);
        newsMapper.updateById(news);
    }

    @Override
    @Transactional
    public void publishNews(Long id) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }
        if (!"approved".equals(news.getStatus())) {
            throw BusinessException.badRequest("只有已通过的新闻才能发布");
        }
        news.setStatus("published");
        news.setPublishTime(LocalDateTime.now());
        newsMapper.updateById(news);
    }

    @Override
    @Transactional
    public void unpublishNews(Long id) {
        News news = newsMapper.selectById(id);
        if (news == null) {
            throw BusinessException.notFound("新闻不存在");
        }
        if (!"published".equals(news.getStatus())) {
            throw BusinessException.badRequest("只有已发布的新闻才能下架");
        }
        news.setStatus("draft");
        news.setPublishTime(null);
        newsMapper.updateById(news);
    }

    private NewsVO toVO(News news) {
        NewsVO vo = new NewsVO();
        vo.setId(news.getId());
        vo.setTitle(news.getTitle());
        vo.setContent(news.getContent());
        vo.setSummary(news.getSummary());
        vo.setCoverUrl(news.getCoverUrl());
        vo.setCategoryId(news.getCategoryId());
        vo.setAuthorId(news.getAuthorId());
        vo.setStatus(news.getStatus());
        vo.setRejectReason(news.getRejectReason());
        vo.setViewCount(news.getViewCount());
        vo.setIsTop(news.getIsTop());
        vo.setPublishTime(news.getPublishTime());
        vo.setCreateTime(news.getCreateTime());
        vo.setUpdateTime(news.getUpdateTime());

        if (news.getCategoryId() != null) {
            Category cat = categoryMapper.selectById(news.getCategoryId());
            if (cat != null) vo.setCategoryName(cat.getName());
        }
        if (news.getAuthorId() != null) {
            var author = userMapper.selectById(news.getAuthorId());
            if (author != null) vo.setAuthorName(author.getNickname() != null ? author.getNickname() : author.getUsername());
        }
        return vo;
    }
}
