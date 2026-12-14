# Java 日志与脱敏示例

以[日志规范](logging.md)为准，示例不替代项目已有实现。

以下标识均为已校验、允许记录的内部业务 ID。示例对应不同处理点，不要求同时打印。

```java
// 反例：无上下文、直接输出对象、原始异常消息
log.info("请求进来了");
log.error("同步失败 " + request, e);
log.warn("同步失败，reason={}", e.getMessage());

// 正例：正常批次汇总，仅在批次结果已确定时记录
log.info("同步结束 event=batch_sync batchId={} total={} success={} failed={} costMs={}",
        batchId, total, success, failed, costMs);

// 正例：预期的重复回调，不是系统故障
log.info("回调已跳过 event=callback taskId={} result=skipped reason=duplicate", taskId);

// 正例：已发出请求但等待响应超时，需要核对结果，不据此自动重发
log.warn("通知结果待核对 event=notify taskId={} result=unknown reason=timeout costMs={}",
        taskId, costMs);

// 正例：最终处理点，已核实整条异常链可安全输出
log.error("同步失败 event=sync taskId={} result=failed reason=write_failed", taskId, e);

// 替代上例：已确认操作失败，但第三方异常内容无法确认安全
log.error("同步失败 event=sync taskId={} result=failed reason=remote_error errorType={}",
        taskId, e.getClass().getName());
```

### 脱敏参考

仅演示项目允许保留部分字符时的处理。以下是格式白名单，不验证号码真实性，不覆盖全球格式，不要求新建同名类。已有更严格规则时沿用。

```java
/** 只展示允许的片段，未识别的格式不返回原值。 */
public final class MaskUtil {
    private static final String HIDDEN = "***";

    private MaskUtil() {
    }

    /** 示例仅支持 11 位、以 1 开头的数字串。 */
    public static String maskMobile(String mobile) {
        if (mobile == null || !mobile.matches("1[0-9]{10}")) {
            return HIDDEN;
        }
        return mobile.substring(0, 3) + "****" + mobile.substring(7);
    }

    /** 仅支持 18 位格式，末位可为 X 或 x。 */
    public static String maskIdCard(String idCard) {
        if (idCard == null || !idCard.matches("[0-9]{17}[0-9Xx]")) {
            return HIDDEN;
        }
        return idCard.substring(0, 6) + "********" + idCard.substring(14);
    }

    /** 示例仅允许 16 至 19 位纯数字卡号展示尾号。 */
    public static String maskBankCard(String cardNo) {
        if (cardNo == null || !cardNo.matches("[0-9]{16,19}")) {
            return HIDDEN;
        }
        return "****" + cardNo.substring(cardNo.length() - 4);
    }

    /** 限定为非凭据类业务标识，掩码不能用于唯一关联。 */
    public static String maskUserId(String userId) {
        if (userId == null || !userId.matches("[A-Za-z0-9_-]{5,64}")) {
            return HIDDEN;
        }
        return userId.charAt(0) + "***" + userId.charAt(userId.length() - 1);
    }
}
```
