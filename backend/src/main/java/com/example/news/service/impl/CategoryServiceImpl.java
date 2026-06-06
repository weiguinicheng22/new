package com.example.news.service.impl;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.common.BusinessException;
import com.example.news.dto.CategoryCreateRequest;
import com.example.news.dto.CategoryUpdateRequest;
import com.example.news.dto.CategoryVO;
import com.example.news.entity.Category;
import com.example.news.mapper.CategoryMapper;
import com.example.news.service.CategoryService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class CategoryServiceImpl implements CategoryService {

    private final CategoryMapper categoryMapper;

    @Override
    public Page<CategoryVO> listCategories(long pageNumber, long pageSize) {
        LambdaQueryWrapper<Category> wrapper = new LambdaQueryWrapper<Category>()
                .orderByAsc(Category::getSortOrder)
                .orderByAsc(Category::getId);

        Page<Category> page = new Page<>(pageNumber, pageSize);
        Page<Category> result = categoryMapper.selectPage(page, wrapper);

        List<CategoryVO> records = result.getRecords().stream().map(this::toVO).toList();
        Page<CategoryVO> voPage = new Page<>(pageNumber, pageSize, result.getTotal());
        voPage.setRecords(records);
        return voPage;
    }

    @Override
    public List<CategoryVO> getAllCategories() {
        List<Category> all = categoryMapper.selectList(
                new LambdaQueryWrapper<Category>()
                        .eq(Category::getStatus, 1)
                        .orderByAsc(Category::getSortOrder)
        );

        List<CategoryVO> vos = all.stream().map(this::toVO).toList();
        return buildTree(vos);
    }

    @Override
    public List<CategoryVO> getAllCategoriesFlat() {
        return categoryMapper.selectList(
                new LambdaQueryWrapper<Category>()
                        .eq(Category::getStatus, 1)
                        .orderByAsc(Category::getSortOrder)
        ).stream().map(this::toVO).toList();
    }

    @Override
    public CategoryVO getCategoryById(Long id) {
        Category cat = categoryMapper.selectById(id);
        if (cat == null) {
            throw BusinessException.notFound("分类不存在");
        }
        return toVO(cat);
    }

    @Override
    @Transactional
    public CategoryVO createCategory(CategoryCreateRequest request) {
        Category cat = new Category();
        cat.setName(request.getName());
        cat.setDescription(request.getDescription());
        cat.setParentId(request.getParentId() != null ? request.getParentId() : 0L);
        cat.setSortOrder(request.getSortOrder() != null ? request.getSortOrder() : 0);
        cat.setStatus(request.getStatus() != null ? request.getStatus() : 1);
        categoryMapper.insert(cat);
        return toVO(cat);
    }

    @Override
    @Transactional
    public CategoryVO updateCategory(Long id, CategoryUpdateRequest request) {
        Category cat = categoryMapper.selectById(id);
        if (cat == null) {
            throw BusinessException.notFound("分类不存在");
        }

        if (StringUtils.hasText(request.getName())) cat.setName(request.getName());
        if (request.getDescription() != null) cat.setDescription(request.getDescription());
        if (request.getParentId() != null) cat.setParentId(request.getParentId());
        if (request.getSortOrder() != null) cat.setSortOrder(request.getSortOrder());
        if (request.getStatus() != null) cat.setStatus(request.getStatus());
        categoryMapper.updateById(cat);

        return toVO(cat);
    }

    @Override
    @Transactional
    public void deleteCategory(Long id) {
        Category cat = categoryMapper.selectById(id);
        if (cat == null) {
            throw BusinessException.notFound("分类不存在");
        }
        long newsCount = categoryMapper.countNewsByCategory(id);
        if (newsCount > 0) {
            throw BusinessException.badRequest("该分类下有 " + newsCount + " 条新闻，无法删除");
        }
        categoryMapper.deleteById(id);
    }

    private List<CategoryVO> buildTree(List<CategoryVO> all) {
        Map<Long, List<CategoryVO>> childrenMap = all.stream()
                .filter(v -> v.getParentId() != null && v.getParentId() != 0)
                .collect(Collectors.groupingBy(CategoryVO::getParentId));

        List<CategoryVO> roots = new ArrayList<>();
        for (CategoryVO vo : all) {
            if (vo.getParentId() == null || vo.getParentId() == 0) {
                vo.setChildren(childrenMap.getOrDefault(vo.getId(), List.of()));
                roots.add(vo);
            }
        }
        return roots;
    }

    private CategoryVO toVO(Category cat) {
        CategoryVO vo = new CategoryVO();
        vo.setId(cat.getId());
        vo.setName(cat.getName());
        vo.setDescription(cat.getDescription());
        vo.setParentId(cat.getParentId());
        vo.setSortOrder(cat.getSortOrder());
        vo.setStatus(cat.getStatus());
        vo.setCreateTime(cat.getCreateTime());
        return vo;
    }
}
