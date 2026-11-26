        import {workspace} from '../workspace.js';
        import {el} from '../dom.js';

        const page = {
  "title": "嫌疑筛查模型版本",
  "module": "模型版本",
  "caption": "筛查模型",
  "detail": "候选与现用模型在同一批留出样本上比较，任一类判对数变少即不得启用。",
  "path": "/models",
  "columns": [
    {
      "name": "code",
      "label": "模型编号"
    },
    {
      "name": "weights",
      "label": "类别权重"
    },
    {
      "name": "active",
      "label": "现用"
    }
  ],
  "layout": "stack",
  "view": "table",
  "actions": [
    {
      "name": "propose",
      "label": "提交候选权重",
      "path": "/models/candidates",
      "fields": [
        {
          "name": "code",
          "label": "候选模型号",
          "kind": "text",
          "initial": "MODEL-2"
        },
        {
          "name": "capture_weight",
          "label": "核对提子权重",
          "kind": "float",
          "initial": 1.5
        },
        {
          "name": "repeat_weight",
          "label": "疑似重复落点权重",
          "kind": "float",
          "initial": 1.5
        }
      ],
      "help": "与现用模型使用同一批留出样本比较。",
      "roles": [
        "operator",
        "reviewer"
      ],
      "success": "已写入"
    },
    {
      "name": "activate",
      "label": "启用候选模型",
      "path": "/models/activate",
      "fields": [
        {
          "name": "token",
          "label": "比较运算号",
          "kind": "token",
          "initial": ""
        }
      ],
      "help": "启用前与当前现用模型重新核对；同类判对数变少则拒绝。",
      "roles": [
        "reviewer"
      ],
      "success": "已启用"
    }
  ]
};

        export const {title} = page;
        export const key = "models";
        export async function render(root, role) {
          await workspace(root, role, page);

        }
