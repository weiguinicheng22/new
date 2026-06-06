package com.example.news.config;

import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.example.news.entity.*;
import com.example.news.mapper.*;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

@Slf4j
@Component
@RequiredArgsConstructor
public class DataInitializer implements CommandLineRunner {

    private final UserMapper userMapper;
    private final RoleMapper roleMapper;
    private final PermissionMapper permissionMapper;
    private final CategoryMapper categoryMapper;
    private final NewsMapper newsMapper;
    private final CommentMapper commentMapper;
    private final PasswordEncoder passwordEncoder;

    @Override
    public void run(String... args) {
        if (userMapper.selectCount(new LambdaQueryWrapper<>()) > 0) {
            log.info("数据库已有数据，跳过初始化");
            return;
        }
        log.info("=== 开始初始化数据库数据 ===");

        // 1. 权限
        Long permDashboard = createPermission("仪表盘", "system", "MENU", 0L, "/dashboard", 1);
        Long permNewsPage = createPermission("新闻管理", "news:page", "MENU", 0L, "/news", 2);
        Long permNewsCreate = createPermission("创建新闻", "news:create", "BUTTON", permNewsPage, null, 1);
        Long permNewsUpdate = createPermission("编辑新闻", "news:update", "BUTTON", permNewsPage, null, 2);
        Long permNewsDelete = createPermission("删除新闻", "news:delete", "BUTTON", permNewsPage, null, 3);
        Long permNewsApprove = createPermission("审核新闻", "news:approve", "BUTTON", permNewsPage, null, 4);
        Long permCategoryPage = createPermission("分类管理", "category:page", "MENU", 0L, "/category", 3);
        Long permCategoryCreate = createPermission("创建分类", "category:create", "BUTTON", permCategoryPage, null, 1);
        Long permCategoryUpdate = createPermission("编辑分类", "category:update", "BUTTON", permCategoryPage, null, 2);
        Long permCategoryDelete = createPermission("删除分类", "category:delete", "BUTTON", permCategoryPage, null, 3);
        Long permCommentPage = createPermission("评论管理", "comment:page", "MENU", 0L, "/comment", 4);
        Long permCommentAudit = createPermission("审核评论", "comment:audit", "BUTTON", permCommentPage, null, 1);
        Long permCommentDelete = createPermission("删除评论", "comment:delete", "BUTTON", permCommentPage, null, 2);
        Long permUserPage = createPermission("用户管理", "user:page", "MENU", 0L, "/user", 5);
        Long permUserCreate = createPermission("创建用户", "user:create", "BUTTON", permUserPage, null, 1);
        Long permUserUpdate = createPermission("编辑用户", "user:update", "BUTTON", permUserPage, null, 2);
        Long permUserDelete = createPermission("删除用户", "user:delete", "BUTTON", permUserPage, null, 3);
        Long permRolePage = createPermission("角色管理", "role:page", "MENU", 0L, "/role", 6);
        Long permRoleCreate = createPermission("创建角色", "role:create", "BUTTON", permRolePage, null, 1);
        Long permRoleUpdate = createPermission("编辑角色", "role:update", "BUTTON", permRolePage, null, 2);
        Long permRoleDelete = createPermission("删除角色", "role:delete", "BUTTON", permRolePage, null, 3);
        Long permAuditPage = createPermission("操作日志", "audit:page", "MENU", 0L, "/audit", 7);

        List<Long> allPermIds = List.of(
                permDashboard, permNewsPage, permNewsCreate, permNewsUpdate, permNewsDelete, permNewsApprove,
                permCategoryPage, permCategoryCreate, permCategoryUpdate, permCategoryDelete,
                permCommentPage, permCommentAudit, permCommentDelete,
                permUserPage, permUserCreate, permUserUpdate, permUserDelete,
                permRolePage, permRoleCreate, permRoleUpdate, permRoleDelete,
                permAuditPage
        );

        // 2. 角色
        Long roleSuperAdmin = createRole("超级管理员", "super_admin", "拥有所有权限");
        Long roleAdmin = createRole("管理员", "admin", "管理系统日常运营");
        Long roleEditor = createRole("编辑", "editor", "管理新闻内容");
        Long roleViewer = createRole("访客", "viewer", "只读浏览权限");

        // 3. 角色-权限绑定
        for (Long permId : allPermIds) {
            roleMapper.insertRolePermission(roleSuperAdmin, permId);
        }
        List<Long> editorPermIds = List.of(
                permDashboard, permNewsPage, permNewsCreate, permNewsUpdate,
                permCategoryPage, permCommentPage, permCommentAudit
        );
        for (Long permId : editorPermIds) {
            roleMapper.insertRolePermission(roleEditor, permId);
        }
        List<Long> viewerPermIds = List.of(
                permDashboard, permNewsPage, permCategoryPage, permCommentPage
        );
        for (Long permId : viewerPermIds) {
            roleMapper.insertRolePermission(roleViewer, permId);
        }
        List<Long> adminPermIds = List.of(
                permDashboard, permNewsPage, permNewsCreate, permNewsUpdate, permNewsDelete, permNewsApprove,
                permCategoryPage, permCategoryCreate, permCategoryUpdate, permCategoryDelete,
                permCommentPage, permCommentAudit, permCommentDelete,
                permUserPage, permRolePage, permAuditPage
        );
        for (Long permId : adminPermIds) {
            roleMapper.insertRolePermission(roleAdmin, permId);
        }

        // 4. 用户
        Long adminUser = createUser("admin", "admin123", "系统管理员", "admin@example.com", "13800000001");
        Long editorUser = createUser("editor", "admin123", "新闻编辑", "editor@example.com", "13800000002");
        Long viewerUser = createUser("viewer", "admin123", "浏览用户", "viewer@example.com", "13800000003");
        Long editor2 = createUser("editor2", "admin123", "高级编辑", "editor2@example.com", "13800000004");
        Long viewer2 = createUser("viewer2", "admin123", "普通访客", "viewer2@example.com", "13800000005");

        // 5. 用户-角色绑定
        userMapper.insertUserRole(adminUser, roleSuperAdmin);
        userMapper.insertUserRole(editorUser, roleEditor);
        userMapper.insertUserRole(viewerUser, roleViewer);
        userMapper.insertUserRole(editor2, roleEditor);
        userMapper.insertUserRole(viewer2, roleViewer);

        // 6. 分类
        Long catTech = createCategory("科技", "科技数码资讯", 0L, 1);
        Long catAI = createCategory("人工智能", "AI相关新闻", catTech, 1);
        Long catInternet = createCategory("互联网", "互联网行业动态", catTech, 2);
        Long catFinance = createCategory("财经", "财经金融资讯", 0L, 2);
        Long catStock = createCategory("股市", "股票市场", catFinance, 1);
        Long catFund = createCategory("基金", "基金理财", catFinance, 2);
        Long catSports = createCategory("体育", "体育赛事新闻", 0L, 3);
        Long catFootball = createCategory("足球", "足球赛事", catSports, 1);
        Long catBasketball = createCategory("篮球", "篮球赛事", catSports, 2);
        Long catEntertainment = createCategory("娱乐", "娱乐八卦资讯", 0L, 4);
        Long catEducation = createCategory("教育", "教育行业新闻", 0L, 5);
        Long catHealth = createCategory("健康", "健康养生资讯", 0L, 6);
        Long catTravel = createCategory("旅游", "旅游出行资讯", 0L, 7);

        // 7. 新闻
        LocalDateTime now = LocalDateTime.now();
        List<News> newsList = new ArrayList<>();

        newsList.add(buildNews("苹果发布新一代M4芯片，性能提升300%",
                "<h2>苹果M4芯片正式发布</h2><p>苹果公司今日正式发布了全新一代M4芯片，采用3纳米制程工艺，CPU性能相比M3提升50%，GPU性能提升300%。</p><p>新款MacBook Pro将率先搭载M4芯片，预计下月上市。分析师认为，这将是苹果在AI PC领域的重要布局。</p>",
                "苹果公司今日正式发布全新一代M4芯片，采用3纳米制程工艺，性能大幅提升。", catTech, adminUser, "approved", 15280L, 1, now.minusDays(1)));

        newsList.add(buildNews("OpenAI推出GPT-5，多模态能力全面升级",
                "<h2>GPT-5震撼发布</h2><p>OpenAI正式发布GPT-5大语言模型，支持文本、图像、音频、视频的多模态输入与输出。</p><p>新模型在推理能力、代码生成、创意写作等方面均有显著提升，上下文窗口扩展至100万token。</p>",
                "OpenAI正式发布GPT-5大语言模型，支持多模态输入与输出，上下文窗口扩展至100万token。", catAI, adminUser, "approved", 23500L, 1, now.minusDays(2)));

        newsList.add(buildNews("华为鸿蒙生态设备突破10亿台",
                "<h2>鸿蒙生态里程碑</h2><p>华为宣布搭载鸿蒙操作系统的设备数量已突破10亿台，涵盖手机、平板、智能穿戴、智能家居等多个品类。</p><p>鸿蒙生态开发者数量超过500万，应用数量超过100万款。</p>",
                "华为宣布搭载鸿蒙操作系统的设备数量已突破10亿台，生态开发者超500万。", catTech, editorUser, "approved", 8900L, 0, now.minusDays(3)));

        newsList.add(buildNews("特斯拉Optimus机器人开始量产",
                "<h2>人形机器人时代来临</h2><p>特斯拉宣布Optimus人形机器人已开始量产，单台成本降至2万美元以下。</p><p>首批产品将用于特斯拉超级工厂内部物流和生产辅助，预计明年向外部客户交付。</p>",
                "特斯拉宣布Optimus人形机器人已开始量产，单台成本降至2万美元以下。", catAI, editor2, "approved", 18600L, 0, now.minusDays(4)));

        newsList.add(buildNews("全球互联网用户突破60亿",
                "<h2>互联网普及率持续增长</h2><p>国际电信联盟最新报告显示，全球互联网用户数量已突破60亿，占全球人口的75%。</p><p>移动互联网是主要增长动力，5G网络覆盖人口超过50%。</p>",
                "国际电信联盟报告显示全球互联网用户突破60亿，占全球人口75%。", catInternet, adminUser, "approved", 3200L, 0, now.minusDays(5)));

        newsList.add(buildNews("央行宣布降准50个基点，释放流动性超万亿",
                "<h2>央行降准释放流动性</h2><p>中国人民银行宣布下调金融机构存款准备金率0.5个百分点，预计释放长期资金约1.2万亿元。</p><p>分析人士认为，此举旨在支持实体经济发展，降低企业融资成本。</p>",
                "中国人民银行宣布下调存款准备金率0.5个百分点，预计释放长期资金约1.2万亿元。", catFinance, adminUser, "approved", 45600L, 1, now.minusHours(6)));

        newsList.add(buildNews("A股三大指数集体大涨，沪指突破3500点",
                "<h2>A股强劲反弹</h2><p>今日A股三大指数集体大涨，上证综指上涨2.5%突破3500点，深证成指上涨3.2%，创业板指上涨4.1%。</p><p>北向资金净买入超200亿元，创近三个月新高。</p>",
                "今日A股三大指数集体大涨，上证综指上涨2.5%突破3500点，北向资金净买入超200亿。", catStock, adminUser, "approved", 28900L, 0, now.minusHours(3)));

        newsList.add(buildNews("新能源基金年内收益超30%",
                "<h2>新能源基金表现亮眼</h2><p>受益于新能源产业链景气度提升，多只新能源主题基金年内收益率超过30%。</p><p>基金经理建议投资者关注锂电、光伏、储能等细分赛道。</p>",
                "受益于新能源产业链景气度提升，多只新能源主题基金年内收益率超30%。", catFund, editorUser, "approved", 6700L, 0, now.minusDays(1)));

        newsList.add(buildNews("中国男足世预赛大胜日本队，创造历史",
                "<h2>国足创造历史</h2><p>在2026年世界杯亚洲区预选赛中，中国男足以3:0战胜日本队，取得历史性胜利。</p><p>武磊梅开二度，张玉宁打入一球，全场球迷沸腾。</p>",
                "中国男足在世预赛中以3:0战胜日本队，武磊梅开二度，取得历史性胜利。", catFootball, editor2, "approved", 128000L, 1, now.minusHours(12)));

        newsList.add(buildNews("NBA季后赛：湖人队4:2淘汰勇士队晋级",
                "<h2>湖人晋级西部决赛</h2><p>NBA季后赛西部半决赛，洛杉矶湖人队以4:2的总比分淘汰金州勇士队。</p><p>勒布朗·詹姆斯场均贡献32分10篮板8助攻，系列赛MVP级表现。</p>",
                "洛杉矶湖人队以4:2总比分淘汰金州勇士队，晋级西部决赛。", catBasketball, adminUser, "approved", 45600L, 0, now.minusHours(24)));

        newsList.add(buildNews("2026冬奥会中国代表团创历史最佳战绩",
                "<h2>冬奥会中国代表团表现出色</h2><p>在2026年米兰冬奥会上，中国代表团共获得12金8银10铜，创下历史最佳战绩。</p><p>短道速滑、自由式滑雪、花样滑冰等项目均有金牌入账。</p>",
                "在2026年米兰冬奥会上，中国代表团共获12金8银10铜，创历史最佳战绩。", catSports, editorUser, "approved", 34200L, 0, now.minusDays(6)));

        newsList.add(buildNews("国产科幻大片《流浪地球3》票房突破100亿",
                "<h2>流浪地球3创造票房神话</h2><p>由郭帆执导的科幻电影《流浪地球3》上映30天，累计票房突破100亿元人民币，刷新中国电影票房纪录。</p><p>影片在海外市场同样表现强劲，全球票房已突破20亿美元。</p>",
                "《流浪地球3》上映30天累计票房突破100亿元人民币，刷新中国电影票房纪录。", catEntertainment, adminUser, "approved", 98500L, 1, now.minusDays(2)));

        newsList.add(buildNews("教育部：2026年高考报名人数再创新高",
                "<h2>高考报名人数创新高</h2><p>教育部公布数据显示，2026年全国高考报名人数达到1350万人，再创历史新高。</p><p>今年将有新增12所本科院校首次招生，增加学位供给约8万个。</p>",
                "教育部公布2026年全国高考报名人数达1350万人，再创历史新高。", catEducation, adminUser, "approved", 12500L, 0, now.minusDays(3)));

        newsList.add(buildNews("国产抗癌新药获批上市，治疗费用降低70%",
                "<h2>国产抗癌新药带来福音</h2><p>国家药品监督管理局批准国产PD-1抑制剂新适应症上市，用于治疗晚期非小细胞肺癌。</p><p>该药治疗费用仅为进口药物的30%，每月治疗费用降至3000元以下。</p>",
                "国家药监局批准国产抗癌新药上市，治疗费用仅为进口药物的30%，每月费用降至3000元以下。", catHealth, adminUser, "approved", 56700L, 1, now.minusDays(1)));

        newsList.add(buildNews("五一假期国内出游人数突破5亿人次",
                "<h2>五一假期旅游火爆</h2><p>文化和旅游部数据显示，五一假期全国国内出游5.2亿人次，同比增长15%，旅游收入超过6000亿元。</p><p>热门目的地前三名为：成都、西安、杭州。小众目的地如淄博、天水热度飙升。</p>",
                "文化和旅游部数据显示五一假期国内出游5.2亿人次，旅游收入超6000亿元。", catTravel, editorUser, "approved", 23400L, 0, now.minusDays(5)));

        newsList.add(buildNews("某科技巨头被曝研发量子计算机",
                "<h2>量子计算新进展</h2><p>据知情人士透露，国内某科技巨头已完成1000量子比特量子计算机的研发，预计年内发布。</p><p>该消息尚未得到官方确认，但已在科技圈引发广泛讨论。</p>",
                "据知情人士透露，国内某科技巨头已完成1000量子比特量子计算机研发。", catTech, editor2, "pending", 0L, 0, null));

        newsList.add(buildNews("新发现：火星地下存在巨大液态水湖",
                "<h2>火星探测重大发现</h2><p>国际科研团队利用火星探测器数据分析发现，火星南极冰盖下存在一个直径约20公里的液态水湖。</p><p>这一发现为火星存在生命提供了新的可能证据。</p>",
                "国际科研团队发现火星南极冰盖下存在直径约20公里的液态水湖。", catTech, editorUser, "pending", 0L, 0, null));

        newsList.add(buildNews("2026年下半年科技趋势预测",
                "<h2>科技趋势展望</h2><p>本文分析了2026年下半年值得关注的十大科技趋势，包括量子计算、室温超导、脑机接口、可控核聚变等前沿领域。</p><p>文章还在完善中。</p>",
                "2026年下半年十大科技趋势预测分析", catTech, editor2, "draft", 0L, 0, null));

        // 批量保存新闻
        for (News n : newsList) {
            newsMapper.insert(n);
        }

        // 8. 评论 (使用已保存的新闻ID)
        createComment(newsList.get(0).getId(), viewerUser, "苹果这次升级很给力，准备入手新MacBook！");
        createComment(newsList.get(0).getId(), editorUser, "M4芯片对AI开发者来说非常友好，期待更多应用场景。");
        createComment(newsList.get(0).getId(), viewer2, "价格如果再亲民一点就好了。");
        createComment(newsList.get(1).getId(), viewerUser, "GPT-5的多模态能力太强了，想试试视频生成功能。");
        createComment(newsList.get(1).getId(), adminUser, "已接入API测试，推理速度提升明显。");
        createComment(newsList.get(5).getId(), viewerUser, "降准利好股市，期待明天开盘。");
        createComment(newsList.get(5).getId(), viewer2, "希望降准能真正惠及中小企业。");
        createComment(newsList.get(8).getId(), viewerUser, "国足终于崛起了！泪目！");
        createComment(newsList.get(8).getId(), viewer2, "武磊永远的神！");
        createComment(newsList.get(8).getId(), editor2, "坚持就是胜利，中国足球未来可期。");
        createComment(newsList.get(9).getId(), viewerUser, "湖人总冠军！");
        createComment(newsList.get(9).getId(), adminUser, "詹姆斯这个年纪还能保持这种状态，历史最佳。");
        createComment(newsList.get(13).getId(), viewerUser, "抗癌药降价是实实在在的民生工程。");
        createComment(newsList.get(13).getId(), viewer2, "希望更多救命药能纳入医保。");
        createComment(newsList.get(14).getId(), viewerUser, "五一去成都玩了一圈，人确实多。");

        log.info("=== 数据库初始化完成 ===");
        log.info("  权限: {} 条", allPermIds.size());
        log.info("  角色: 4 个 (super_admin, admin, editor, viewer)");
        log.info("  用户: 5 个 (admin, editor, viewer, editor2, viewer2)");
        log.info("  分类: 13 个");
        log.info("  新闻: {} 篇", newsList.size());
        log.info("  评论: 15 条");
        log.info("  登录账号: admin / editor / viewer  密码: admin123");
    }

    private Long createPermission(String name, String code, String type, Long parentId, String path, Integer sort) {
        Permission p = new Permission();
        p.setPermName(name);
        p.setPermCode(code);
        p.setPermType(type);
        p.setParentId(parentId);
        p.setPath(path);
        p.setSortOrder(sort);
        permissionMapper.insert(p);
        return p.getId();
    }

    private Long createRole(String name, String code, String description) {
        Role r = new Role();
        r.setRoleName(name);
        r.setRoleCode(code);
        r.setDescription(description);
        r.setStatus(1);
        roleMapper.insert(r);
        return r.getId();
    }

    private Long createUser(String username, String password, String nickname, String email, String phone) {
        User u = new User();
        u.setUsername(username);
        u.setPassword(passwordEncoder.encode(password));
        u.setNickname(nickname);
        u.setEmail(email);
        u.setPhone(phone);
        u.setStatus(1);
        userMapper.insert(u);
        return u.getId();
    }

    private Long createCategory(String name, String description, Long parentId, Integer sortOrder) {
        Category c = new Category();
        c.setName(name);
        c.setDescription(description);
        c.setParentId(parentId);
        c.setSortOrder(sortOrder);
        c.setStatus(1);
        categoryMapper.insert(c);
        return c.getId();
    }

    private News buildNews(String title, String content, String summary, Long categoryId, Long authorId,
                           String status, Long viewCount, Integer isTop, LocalDateTime publishTime) {
        News n = new News();
        n.setTitle(title);
        n.setContent(content);
        n.setSummary(summary);
        n.setCategoryId(categoryId);
        n.setAuthorId(authorId);
        n.setStatus(status);
        n.setViewCount(viewCount);
        n.setIsTop(isTop);
        n.setPublishTime(publishTime);
        n.setCoverUrl("https://picsum.photos/seed/" + Math.abs(title.hashCode()) + "/800/400");
        return n;
    }

    private void createComment(Long newsId, Long userId, String content) {
        Comment c = new Comment();
        c.setNewsId(newsId);
        c.setUserId(userId);
        c.setContent(content);
        c.setParentId(0L);
        c.setStatus(1);
        commentMapper.insert(c);
    }
}
