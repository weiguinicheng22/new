package com.example.news.service;

import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.example.news.dto.CategoryCreateRequest;
import com.example.news.dto.CategoryUpdateRequest;
import com.example.news.dto.CategoryVO;

import java.util.List;

public interface CategoryService {

    Page<CategoryVO> listCategories(long page, long pageSize);

    List<CategoryVO> getAllCategories();

    List<CategoryVO> getAllCategoriesFlat();

    CategoryVO getCategoryById(Long id);

    CategoryVO createCategory(CategoryCreateRequest request);

    CategoryVO updateCategory(Long id, CategoryUpdateRequest request);

    void deleteCategory(Long id);
}
